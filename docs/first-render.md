# Get Render Box running

Install the engine on your own computer, render a one-page poster, and check that the file you downloaded is the one
the engine made.

<img src="media/first-render-poster.webp" width="560" alt="The poster this page makes: a cream headline, Hello from Render, on a dark blue page">

This page is about the open engine you run yourself. The hosted Superdirector Cloud Render Box is a separate service
with its own tools, limits and price, described in its own documentation.

You need a Bash-like shell with `curl`, `jq` and Python 3 (on Windows, Git Bash). It takes a few minutes and needs no
GPU.

## Install the engine

```bash
git clone https://github.com/enlightenanimation/render-box.git
cd render-box
python3 -m venv .venv
. .venv/bin/activate        # on Windows: . .venv/Scripts/activate
python -m pip install aiohttp
python -m render.cli setup
python -m render.cli serve
```

`render setup` finds the tools you already have and offers to download the rest. This page needs only Typst and its
fonts (`render setup --only typst fonts`). Leave `serve` running. Each download is asked for, with its licence; one
to know: Manim (`python.manim`) comes with PyPI's `av` wheel, which bundles an FFmpeg with x264 and x265
(GPL-2.0-or-later). The Docker image builds `av` from source on its own LGPL FFmpeg instead.

At the end of `render setup` (and in `render serve` startup output), Render Box also prints the configured
`RENDER_KNOWLEDGE_MCP_URL` (default `https://superdirector.app/mcp/knowledge`, free with a SuperDirector account; sign-in opens in your AI app) so you can
optionally connect the SuperDirector Knowledge MCP to your AI agent for 2,600+ style and pipeline recipes:

```bash
claude mcp add --transport http render-knowledge https://superdirector.app/mcp/knowledge
# or Codex:
codex mcp add render-knowledge --url https://superdirector.app/mcp/knowledge
```

Set `RENDER_KNOWLEDGE_MCP_URL=<your-url>` to point at your own Knowledge MCP server, or `RENDER_KNOWLEDGE_MCP_URL=off`
for strict air-gapped offline use. Local rendering never requires it.

Blender work needs Blender and Render Box's own Blender scripts. The scripts use Blender's Python API, so they are
GPL-3.0-or-later and live in their own repository, [render-box-blender](https://github.com/enlightenanimation/render-box-blender). `render setup --only blender` fetches both: the scripts at the
commit this repository pins, each checked by SHA-256.

<details>
<summary>Or run it in Docker, or as a package</summary>

**Docker** (Linux amd64 or arm64). The first build downloads the whole toolchain, so it takes a while. The volume
keeps your keys and worlds across restarts, and outputs for 24 hours. The port is only open on `127.0.0.1`.

```bash
docker build -f render/images/Dockerfile -t render-box:local render
docker run -d --name render --rm -p 127.0.0.1:8080:8080 --shm-size=2g \
  -v render-data:/data render-box:local
```

**As a package**, with pipx or uv:

```bash
pipx install .     # or: uv tool install .
render setup
render serve
```

`--yes` says yes to every download, and `--json` prints a report.

</details>

## Connect

Open a second terminal in the same folder, point it at the engine and load your key. The key is a password: keep it in
this terminal.

```bash
export RENDER_URL=http://127.0.0.1:8080

export RENDER_KEY="$(python3 -m render.cli key)"                  # from the checkout
# export RENDER_KEY="$(render key)"                                # as a package
# export RENDER_KEY="$(docker exec render python3 -m render.cli key)"  # Docker

curl -fsS "$RENDER_URL/health" | jq '.host | {arch, vcpu, gib, machines, isolation}'
```

If you set a custom `RENDER_DATA` for the server, set the same one here, as an absolute path. Then, in a fresh folder,
ask whether Typst is ready:

```bash
render_api() {
  curl --fail-with-body --silent --show-error \
    -H "Authorization: Bearer $RENDER_KEY" \
    -H 'Content-Type: application/json' "$@"
}

op="$(render_api "$RENDER_URL/render/ops" |
  jq -ce '.ops[] | select(.name == "typst.compile")')"
printf '%s\n' "$op" | jq '{name, version, available, unavailable}'
op_version="$(printf '%s\n' "$op" | jq -er 'select(.available != false) | .version')"
```

<img src="media/first-render-engine-up.webp" width="880" alt="Two terminals. The first runs render serve and says it is listening on 127.0.0.1:8080 with 14 ops available. The second shows the host as arm64 with 2 machines, and typst.compile with available true, marked.">

That is what the two terminals showed on a Mac. If `available` is false, run `render setup --only typst fonts`, restart
the server, and ask again.

## Render the poster

A world is a folder of named files with a version history. One small file is enough for this poster.

```bash
cat > poster.typ <<'TYPST'
#set page(width: 16cm, height: 9cm, margin: 1.4cm, fill: rgb("#14263b"))
#set text(size: 16pt, fill: rgb("#dbe8f4"))
#v(1.2cm)
#text(size: 34pt, weight: "bold", fill: rgb("#fef5df"))[Hello from Render]
#v(0.35cm)
A Typst page rendered from world version 0.
TYPST

world_record="$(jq -Rs '{files: [{path: "poster.typ", content_base64: (@base64)}]}' poster.typ |
  render_api --data-binary @- "$RENDER_URL/render/worlds")"
world="$(printf '%s\n' "$world_record" | jq -er '.world')"
printf '%s\n' "$world_record" | jq '{world, version}'

jq -n --arg world "$world" --argjson op_version "$op_version" \
  '{
    schema: "render.call.v2",
    op: "typst.compile",
    op_version: $op_version,
    world: {id: $world, version: 0},
    idempotency_key: ("poster-" + $world + "-v0"),
    params: {document: "poster.typ", format: "png", ppi: 144}
  }' |
  render_api --data-binary @- "$RENDER_URL/render/calls" > call.json

call_id="$(jq -er '.call_id' call.json)"
for attempt in 1 2 3 4 5 6; do
  state="$(jq -er '.state' call.json)"
  case "$state" in
    queued|running)
      render_api -X POST "$RENDER_URL/render/calls/$call_id/wait?seconds=45" > call.json || break
      ;;
    *) break ;;
  esac
done
jq '{state, error, outputs: [.outputs[]? | {path, bytes, sha256}]}' call.json
```

Sending the same idempotency key with the same request returns the same call, so a retry is safe. If the state is
still `queued` or `running`, wait again. If it failed, read its `error`.

## Check what you got

The receipt gives each file's size and SHA-256, and a signed link that needs no key. This downloads the PNG and
compares it with the receipt:

```bash
png="$(jq -ce 'select(.state == "succeeded") | .outputs[] | select(.path | endswith(".png"))' call.json)"
if [ -n "$png" ]; then
  curl -fsS "$(printf '%s\n' "$png" | jq -er '.url')" -o poster.png
  expected="$(printf '%s\n' "$png" | jq -er '.sha256')"
  bytes="$(printf '%s\n' "$png" | jq -er '.bytes')"
  python3 - "$expected" "$bytes" <<'PY'
from hashlib import sha256
from pathlib import Path
import sys

data = Path("poster.png").read_bytes()
if len(data) != int(sys.argv[2]) or sha256(data).hexdigest() != sys.argv[1]:
    raise SystemExit("poster.png does not match the receipt")
if not data.startswith(b"\x89PNG\r\n\x1a\n"):
    raise SystemExit("poster.png has no PNG signature")
print(f"Verified poster.png ({len(data)} bytes)")
PY
fi
```

<img src="media/first-render-receipt.webp" width="880" alt="The receipt of the poster call: state succeeded, the PNG of 29512 bytes and its SHA-256, both marked, then the call's log file, then the check's answer: Verified poster.png (29512 bytes).">

The marked size and checksum are what the download must match; the second file is the call's log. Open `poster.png`:
it should look like the picture at the top. The checksum proves the bytes are the ones the engine made. Only looking
proves it is what you wanted.

## Save a second version

Change the headline in `poster.typ` (here to "Hello again", and the last line to version 1), then save it as the
world's next version:

```bash
jq -Rs '{if_version: 0, write: [{path: "poster.typ", content_base64: (@base64)}]}' poster.typ |
  render_api --data-binary @- "$RENDER_URL/render/worlds/$world/files" |
  jq '{world, version, parent}'

render_api "$RENDER_URL/render/worlds/$world"
```

To render it, send the same call with `world.version` 1 and a key ending in `-v1`.

<img src="media/first-render-versions.webp" width="880" alt="Two posters side by side: world version 0 says Hello from Render, world version 1 says Hello again.">

Version 0 is still there. `if_version` stops you from overwriting someone else's newer edit to the same file: on a
conflict, read the latest version and merge. The [worlds skill](../skills/render-box-worlds/SKILL.md) covers forks,
export and import.

<details>
<summary>Optional: hand the world to someone as a file</summary>

```bash
# "render" is there when you installed the package; from a checkout, run these in its folder and write
# "python3 -m render.cli" in place of "render"
render_api --data '{"versions": "all"}' "$RENDER_URL/render/worlds/$world/export" > export.json
curl -fsS "$(jq -er '.url' export.json)" -o poster.rwb
render world pack poster.rwb          # writes poster.rwb.gz and poster.rwb.gz.json

# On the other engine, with its own RENDER_URL and RENDER_KEY:
# render world fetch poster.rwb.gz --manifest poster.rwb.gz.json
```

`pack` compresses the bundle and writes a manifest with both files' sizes and SHA-256; `fetch` checks the file against
it before importing anything. Packing has been run on a hosted export of The Iris (147,456 bytes down to 38,945).
On 23 December 2026 these commands, and the fetch into a second self-hosted engine, ran on Ubuntu 24.04 (x86_64).

</details>

## From an agent

[Connect your MCP client](agents.md) and every route above is a tool with the same arguments; the same poster as tool
calls is on [the agents page](agents.md#a-first-render-as-tool-calls). The CLI has it too (`render --help`). A task to
give your agent:

> Use Render Box to save a one-page Typst poster in a new world. Render version 0 to PNG, download it, and report the
> world version, file size and SHA-256 you measured next to the ones in the receipt. Save a headline change as a new
> version and keep the original.

## What it runs on

On 4 December 2026 every block on this page ran as written on a Mac (arm64, Python 3.12, from the checkout), and the
pictures are from that run: the poster was 29,512 bytes and matched its receipt. On 23 December 2026 they ran on
Ubuntu 24.04 (x86_64, Python 3.13, from the checkout), and the poster had the same 29,512 bytes. The install workflow also runs its
own version of these steps on each install route ([`render/ci/first_render.py`](../render/ci/first_render.py)).

<details>
<summary>Each route's latest result, what is not yet verified, and the hardware</summary>

Each install job starts the engine and runs the first-render check; "passed" means every step passed, with each
download matching its receipt. Runs are of the install workflow ([`.github/workflows/doors.yml`](../.github/workflows/doors.yml))
before this repository was published; their logs stayed in the project's private repository.

| Route | Latest result |
| --- | --- |
| Docker, Linux amd64 and arm64 | Passed, 29 November 2026. |
| Checkout and pipx on Ubuntu and Windows | Passed, 26 November 2026. |
| Checkout and pipx on macOS | Passed, 26 November 2026. The checkout route also ran by hand on 4 December 2026. |

Not yet verified: `pipx install .` and `uv tool install .` as written, the `render key` lines, Python other than 3.12,
Windows on Arm, Linux other than Ubuntu 24.04, and Docker Desktop on macOS or Windows. No GPU operation is offered on
a self-hosted engine. To size a host, see [self-hosting](self-hosting.md#size-the-host).

From [the image's recipe](../render/images/Dockerfile) and [manifest](../render/images/open/MANIFEST.json):

- **Video** is VP9 with Opus in WebM; an output named `.mp4` is written as `.webm`. There is no H.264 or HEVC encoder:
  `docker exec render enable-openh264` downloads Cisco's OpenH264 for calls that ask for `h264` (not yet verified).
- **Blender** is installed on first use with `docker exec render /opt/render/blender.sh enable-blender` (about 407 MB
  to download); restart afterwards. On arm64 it installs Ubuntu's Blender package (4.0.2), which brings Ubuntu's FFmpeg libraries, a GPL build with
  x264 and x265; a render with it is not yet verified. The engine's own Blender scripts (GPL-3.0-or-later, from [render-box-blender](https://github.com/enlightenanimation/render-box-blender)) are fetched by the image build, at the
  pinned commit.
- **Missing:** GSAP; `media.evidence` (the image's FFmpeg lacks `blackframe`); `deep-filter` on arm64, where
  `audio.clean` falls back to `ffmpeg_afftdn`.
- **Frames** come out as PNG, or OpenEXR (not yet verified). Typst gives PNG and PDF. Everything else is in
  [what's inside](ml-models.md).

| Machine | Seen |
| --- | --- |
| CPU, Linux amd64 | The install checks, on GitHub's runners. About 10 s a Cycles frame at 640x360 and 8 samples. |
| CPU, Linux arm64 | The Docker checks passed, 29 November 2026. Blender: not yet verified. |
| CPU, macOS and Windows | The first-render check passed. Timings: not yet verified. |
| GPU | No evidence on a self-hosted install. |

Moving a world from a hosted engine to a self-hosted one, or between two self-hosted engines, is not yet verified.

</details>

## When something goes wrong

Start with `render ops list` (or `GET /render/ops`). Every operation the host cannot run is listed with the reason and
the fix.

<details>
<summary>What you see, why, and the fix</summary>

| You see | Why | Fix |
| --- | --- | --- |
| 401 `RENDER_KEY_REQUIRED` | No key, or the wrong one. | Send `Authorization: Bearer <key>`, as in [Connect](#connect). |
| `connection refused` on 8080 | The engine is not running, or the port is not published. | Start it; check `-p 127.0.0.1:8080:8080`. |
| `pip install` fails with `CERTIFICATE_VERIFY_FAILED` | Python from python.org on macOS has no certificates yet. | Run its `Install Certificates.command`, or `export SSL_CERT_FILE=/etc/ssl/cert.pem` before `pip` and `render setup`. |
| Chrome ops unavailable ("needs a 2048 MiB /dev/shm") | `/dev/shm` is too small. | Docker: `--shm-size=2g`. Elsewhere, enlarge `/dev/shm`. |
| Blender ops unavailable | Blender, or the engine's Blender scripts from render-box-blender, are not set up. | Docker: `docker exec render /opt/render/blender.sh enable-blender`, then restart. Otherwise `render setup --only blender`. |
| An op unavailable, naming a tool | The tool is missing. | `render setup`. On native Linux, transcription and the vision models need the Docker image. |
| `NOT_IN_IMAGE` asking for h264 | No H.264 encoder here. | Use the default (VP9 in WebM), or run `enable-openh264` in the image. |
| `NOT_IN_IMAGE`: page calls gsap | GSAP is not carried. | Use CSS, the Web Animations API, Three.js, p5.js, D3 or Lottie. |
| A download link answers 403 or 404 | The link expired, or the file was swept after a day. | `call_get` gives fresh links; download within 24 hours. |
| Links point at `127.0.0.1` from another machine | `RENDER_PUBLIC_URL` is not set. | Set it to the address callers use, and restart. |
| An upload through a proxy fails with 413 | The proxy's body limit. | Raise it to 5000 MiB or more ([proxy settings](self-hosting.md#behind-a-proxy-with-tls)). |
| `unshare failed: Operation not permitted` | Docker's default profile forbids namespaces. | Expected; ops then run as a child process ([isolation](self-hosting.md#how-much-ops-are-kept-apart)). |
| `RENDER_TENANT_BUSY` | Your key has many calls open. | Wait `retry_after_s` and send the same body again. |
| A call stays `queued` | Every machine is busy, or a session holds one. | Close sessions; add machines with `RENDER_MACHINES`. |
| Data gone after the container was removed | The data folder was not a volume. | Always mount `-v render-data:/data`. |
| macOS: a fetched tool "cannot be opened" | Gatekeeper quarantine. | Allow it in System Settings, Privacy and Security. |
| Apple-chip Mac: Blender missing in Docker | There is no Linux arm64 Blender build from blender.org. | Install Blender natively with `render setup --only blender`. |

</details>
