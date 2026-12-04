# Join, subtitle and package recipes

Shapes checked against the ops' parameter tables and the packager's own build check, not rendered. Read each op's
`op_version` from `ops_list`. Each input also carries `url`, `sha256` and `bytes` (see `render-box`).

## 1. Join three matching parts, then check the result

```json
{"schema": "render.call.v2", "op": "media.join", "op_version": 1,
 "params": {"parts": ["a.mp4", "b.mp4", "c.mp4"], "container": "mp4"},
 "inputs": [{"name": "a.mp4"}, {"name": "b.mp4"}, {"name": "c.mp4"}],
 "idempotency_key": "join-0001"}
```

Name `out/join.mp4` as the `file` of `media.verify` with the duration you expect (the parts' lengths added) and read
`passed` in `out/verify.json`.

## 2. Attach subtitles as a soft track

```json
{"schema": "render.call.v2", "op": "ffmpeg.run", "op_version": 2,
 "params": {"args": ["-i", "join.mp4", "-i", "transcript.srt", "-map", "0", "-map", "1", "-c", "copy",
                     "-c:s", "mov_text", "out/final.mp4"]},
 "inputs": [{"name": "join.mp4"}, {"name": "transcript.srt"}],
 "idempotency_key": "subs-0001"}
```

## 3. Package one input as DASH and HLS (open image, bash sandbox)

`sandbox.run {runtime: "bash", entry: "pack.sh"}` with inputs `pack.sh` and `in.mp4`:

```bash
#!/bin/bash
set -euo pipefail
. /opt/tools/env.sh 2>/dev/null || true
mkdir -p out && cd out
/opt/tools/bin/packager "in=../in.mp4,stream=video,output=v.mp4" "in=../in.mp4,stream=audio,output=a.mp4" \
  --mpd_output m.mpd
/opt/tools/bin/packager "in=../in.mp4,stream=video,output=hv.mp4,playlist_name=v.m3u8" \
  "in=../in.mp4,stream=audio,output=ha.mp4,playlist_name=a.m3u8" --hls_master_playlist_output m.m3u8
mediainfo --Output=JSON v.mp4 > v.json
```

The packager re-encodes nothing: it packages what the file already holds. Its build check used VP9 video and Opus
audio in an MP4 and counted two representations in the MPD.
