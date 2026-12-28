# Run it for yourself or a team

Render Box is one process on one machine; this page shows how it works, how to put it behind TLS for a team, and what
it does and does not protect.

This page is about the open engine you run yourself. The hosted Superdirector Cloud Render Box is a separate service
with its own tools, limits and price, described in its own documentation.

<img src="media/self-hosting-how.webp" width="880" alt="Your agent sends a call with its key to Render Box, which hands it to a free worker; the worker writes outputs and a receipt to the data folder, and the agent gets a signed link per file">

## Quickstart

Install tools and start the v0.2.8 open engine locally (Python 3.12+ and [uv](https://docs.astral.sh/uv/getting-started/installation/); no GPU required):

```bash
# 1. Fetch Typst and fonts, then start the server on 127.0.0.1:8080
uvx render-box-engine setup --only typst fonts
uvx render-box-engine serve

# 2. In a second terminal, read your key and check engine health
export RENDER_KEY="$(uvx render-box-engine key)"
curl -fsS -H "Authorization: Bearer $RENDER_KEY" http://127.0.0.1:8080/health
```

For Docker setup and your first rendered poster, see [First render](first-render.md).

## How it works

Your agent sends a call through one door, over HTTP or MCP, with its key. The engine checks the call against the
operation catalogue, waits for a free machine, and hands it to a worker. A machine is a share of the host: the engine
splits the cores and memory into `RENDER_MACHINES` equal parts. The worker downloads each input by a signed link,
checks its SHA-256, runs the tool and uploads only the outputs the operation declares. You get back a receipt with each
file's size, SHA-256 and a fresh link. Workers never hold a key.

There is no database. Everything lives in one data folder: the keys, the signing secret, uploads and outputs (kept 24
hours), worlds (kept until you delete them) and a ledger of calls (kept two days).

## Settings

| Setting | What it does |
| --- | --- |
| `RENDER_DATA` | The data folder. `/data` in Docker; a per-user folder on a native install. |
| `RENDER_PORT` | The HTTP port. Default `8080`. |
| `RENDER_BIND` | The listen address. `127.0.0.1` on a native install, `0.0.0.0` inside the container. |
| `RENDER_PUBLIC_URL` | The address put in signed links. Default `http://127.0.0.1:<port>`; behind a proxy, the address callers use. |
| `RENDER_MACHINES` | How many worker shares. Default one per four cores, at least one and at most four. |
| `RENDER_KNOWLEDGE_MCP_URL` | Suggested Knowledge MCP endpoint. Default `https://superdirector.app/mcp/knowledge` (free with a verified SuperDirector account); set any `http(s)` URL to use your own Knowledge MCP server, or `off` / `""` to disable. Render Box never calls it; an agent that connects sends its search words and read paths there, never files, renders or keys. |
| `RENDER_REPORT` | `off` by default. `on` lets your agent send the Superdirector MCP a summary of each call (its operation, version, seconds, machine type, and output sizes and hashes; never files, links, parameters or keys). The engine itself sends nothing either way and reports the choice as `host.report`. |

## Size the host

- Give each machine 4 or more cores and 8 GiB or more of memory. A 16-core host runs four machines by default.
- Blender needs about 6 GiB a scene and a Chrome capture a few GiB. The smallest sensible shared server is 16 GiB with
  two machines.
- Disk: the Docker image is several GB, Blender adds 1.3 GB, and outputs (up to 4 GiB each) stay for a day.
- Cycles runs on CPU. There is no GPU tier.

Your engine says what this host cannot run yet, and what to install:

<img src="media/self-hosting-ops.webp" width="880" alt="render ops list on a Mac: 14 operations available, and the reasons the others are not, each with the setup command that fixes it">

## Behind a proxy with TLS

Set `RENDER_PUBLIC_URL` to the address callers use (`https://render.example.com`), because every signed link carries
it. Never publish the engine's port to the internet without TLS, because the key is in every request.

<img src="media/self-hosting-proxy.webp" width="880" alt="Your team's agents reach a TLS proxy over HTTPS; the proxy passes plain HTTP to Render Box on 127.0.0.1:8080; the workers' own reads and writes go back out through the proxy">

The engine's own workers read and write through those links too, so a 4 GiB output goes through your proxy: no small
body limits, no short timeouts. Caddy (TLS is automatic):

```caddyfile
render.example.com {
    request_body {
        max_size 5GiB
    }
    reverse_proxy 127.0.0.1:8080 {
        flush_interval -1
        transport http {
            read_timeout 3600s
        }
    }
}
```

A native engine listens on `127.0.0.1` unless you set `RENDER_BIND`, so the proxy is its only door. The image listens
on every address inside the container, so publish its port on `127.0.0.1`.

<details>
<summary>nginx, and what any proxy must allow</summary>

nginx (bring your own certificate):

```nginx
server {
    listen 443 ssl;
    server_name render.example.com;
    client_max_body_size 5g;          # caller uploads up to 5000 MiB; worker outputs up to 4 GiB
    proxy_request_buffering off;      # stream request bodies; do not stage them in nginx
    proxy_buffering off;              # stream large GETs; do not spool them to nginx's temp files
    proxy_http_version 1.1;
    proxy_read_timeout 3600s;         # a long wait or a world copy outlives the 60 s default
    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
    }
}
```

These values were read from the engine's code, not tested on a real proxy.

| Setting | Value |
| --- | --- |
| Body size | At least 5,242,880,000 bytes (5000 MiB), the largest upload. nginx `5g` fits. In Caddy write `5GiB`: Caddy's `5GB` is 5,000,000,000 bytes, too small. |
| Request buffering | Off, so bodies stream (`proxy_request_buffering off`). |
| Response buffering | Off for `/render/blobs/`, whose downloads reach 4 GiB (nginx `proxy_buffering off`; Caddy `flush_interval -1`). |
| Read timeout | 3600 s or more: waits hold a request up to 180 s, and world copies may take 900 s. |
| Speed | 4 MB/s or more between workers and the proxy. |
| Range | Pass `Range` through and answer `206`: workers read inputs in parts of up to 32 MiB. |
| Headers | Pass `x-ms-blob-type`, `x-ms-blob-condition-appendpos`, `x-ms-blob-condition-maxsize` and `comp=appendblock` unchanged. |
| TLS | A certificate the host's Python trusts. Workers verify it and have no override. |
| Hairpin | Workers on the host must reach `RENDER_PUBLIC_URL`. |
| Protocol | HTTP/1.1 to the engine (`proxy_http_version 1.1`). |

</details>

## Keys

The first start writes one key for one tenant, `local`, to `tenants.json` in the data folder; `render key` prints it.
To hand out more keys, write your own tenants file, point `RENDER_TENANTS_FILE` at it and restart:

```json
{"<a key of at least 32 characters>": {"tenant": "team-a", "ops": "*", "priorities": ["normal", "low"], "max_running": 4}}
```

Keys on one engine are for one trusted team. For people who do not trust each other, run one engine each.

<details>
<summary>The fields, rotating a key, and several tenants</summary>

`ops` is `"*"` or a list, `priorities` come from `high`, `normal` and `low`, and `max_running` caps a key's running
calls. A bad entry stops the engine at start and names itself. To rotate a key, edit the file and restart.

A native engine accepts one tenant only (`NATIVE_ONE_TENANT`). The Docker image accepts several, but their ops all run
as the same user, so tenants are not a security boundary against a tenant who can run code.

</details>

## Use it with the Superdirector MCP

Your agent can plan on the Superdirector MCP (the Knowledge Index, routes, receipts) and run every job here. The
person's agent makes each call to this engine itself. Superdirector stores only the address you give it and never
connects to it, so no request from Superdirector's servers reaches your machine or your network.

1. Start the engine and check it. The start block prints the address to use (`set your machine there to ...`).

   ```bash
   uvx render-box-engine serve
   ```

   ```bash
   curl -s -H "Authorization: Bearer $(uvx render-box-engine key)" http://127.0.0.1:8080/health
   ```

   The answer's `engine` block gives `version`, `contract` (2), `verbs_sha256` and `ops_sha256`. `ops_list` carries
   the same block.

2. Connect both servers to your agent. This engine, in Claude Code:

   ```bash
   claude mcp add --transport http render http://127.0.0.1:8080/render/mcp --header "Authorization: Bearer $(uvx render-box-engine key)"
   ```

   or, for a client that reads a JSON file:

   ```json
   {
     "mcpServers": {
       "render": {"type": "http", "url": "http://127.0.0.1:8080/render/mcp",
                  "headers": {"Authorization": "Bearer ${RENDER_KEY}"}}
     }
   }
   ```

   Then Superdirector beside it: open [Superdirector](https://superdirector.app/render), choose **Connect your AI**,
   and follow the steps for your client. It signs you in; no Render Box key goes there.

3. Tell your agent once: "Set my Render Box machine to http://127.0.0.1:8080, label laptop." It calls
   `render_machine` on Superdirector, which saves the address on your workspace. Only a workspace owner or admin may
   change it, and every render answer names the machine first, so nobody in the workspace sends inputs to another
   machine without seeing it. Superdirector accepts `https://` with a host name, or `http://` only for `127.0.0.1`,
   `[::1]` or `localhost`. A team server goes behind the TLS proxy above, with `RENDER_PUBLIC_URL` set to its public
   address.

From then on a render works like this:

- Superdirector's `render_quote` answers with 0 credits, the route, a plan receipt, read links for any Superdirector
  files the call uses (one hour, one per file), and the exact `call_start` arguments. `render_start` there refuses with
  `RENDER_MACHINE_OWN` and says to run the call on your engine.
- Your agent sends the call to this engine. Its worlds, outputs and keys stay here.
- To keep an output on Superdirector, your agent uploads it with `fs_upload`. Superdirector never fetches from your
  engine.
- A hosted world moves here with `world_export` on Superdirector and `world_import` on this engine.

What stays where:

| Your machine | Superdirector |
| --- | --- |
| Compute, tools and images | The Knowledge Index, routes, skill and plan receipts |
| Worlds and their versions | Generation providers and their keys (`gen_start` is hosted and priced) |
| The engine key | Films: they need the hosted verified replay to publish |
| Outputs and the ledger of your calls | Your Superdirector files |

Your agent passes the engine's `engine` block to Superdirector, which compares it with each published release. A route
step this machine cannot run (an operation it lacks, an older version, or one listed unavailable) is marked, and
another route is offered. A different `contract` is refused with the upgrade command. A build Superdirector does not
know is matched by the operations your agent lists, never guessed.

The results report is off unless you set `RENDER_REPORT=on`; the start block says which, and what it would send.

## Capacity, disk and upgrades

<details>
<summary>Queues, sweeping, backups and upgrades</summary>

- **Capacity.** A call that finds every machine busy waits as `queued`, up to an hour. A key with many calls running
  is told to wait (`RENDER_TENANT_BUSY`). An open session holds a machine until it is closed or idle.
- **Sweeping.** Staging files older than 24 hours are swept hourly, so download outputs within a day. Worlds stay until
  `world_delete`.
- **Backups and moves.** Stop the engine and copy the data folder as the engine's user (root in the image). Keep the
  same `RENDER_PUBLIC_URL`, or old links stop working.
- **Upgrades.** Stop the engine and start the new version on the same folder. Queued and running calls are picked up
  again, open sessions are closed, and finished calls keep their answers. Tools fetched by `render setup` survive.

</details>

## What it protects, and what it does not

Every route under `/render/` needs a key, and a key reaches only its own tenant's calls, files, sessions and worlds.
How far ops are kept from the engine's own files depends on the host, and `/health` says which:

<img src="media/self-hosting-health.webp" width="880" alt="The host block of an engine on a Mac: isolation engine-user, and a note that it is for one trusted team per engine">

<details>
<summary>What it does, and what it does not</summary>

It does:

- Every route under `/render/` needs a key; `GET /health` and signed file links are the only exceptions. There is no
  open mode.
- A key reaches only its own tenant's calls, files, sessions and worlds. File links are signed, scoped and expire.
- When the host block in `/health` says `pidns` or `user` (the Docker image run as root, as it ships), ops run as one
  unprivileged user with no capabilities, and never see the keys or the signing secret.
- When an op ends, times out or is cancelled, the engine kills every process left in its process group. Under
  `pidns`, everything the op started dies with it.
- Inputs, outputs, uploads and world files have size limits, enforced as the bytes move.

It does not:

- Separate tenants who can run code. In the Docker image every tenant's ops and Blender sessions run as the same user.
  Tenants are a convenience for one trusted team, not a security boundary.
- Keep ops from the engine's files when the host block says `engine-user` or `none`, in Docker as well. Then an op can
  read `tenants.json`, and any key that may run code can act with every key on that engine.
- Stop a process that leaves the op's group, unless the host block says `pidns`.
- Cap open calls or uploads per tenant, unless an entry sets `max_running`.

</details>

## How much ops are kept apart

Run the container when you can: as root with Docker's default capabilities, it drops each op to its own unprivileged
user. Without Docker, ops run as your own user, with nothing between them and your account.

<details>
<summary>The three answers in <code>/health</code>, and where to run it</summary>

At start the engine tries to give each op its own process namespace, and reports what it got in `/health`:

- `pidns`: each op is the first process of its own namespace, so everything it starts ends with it.
- `user`: ops run as one unprivileged user (uid 1000) shared by every tenant. This is the usual answer in Docker,
  whose default profile refuses namespaces.
- `engine-user` or `none`: ops run as the engine's own user and can read `tenants.json`.

`--cap-add SYS_ADMIN` can make `pidns` possible, though Ubuntu's and Debian's default AppArmor profile may still block
it, so read the host block after any change. Rootless Docker runs the plain `docker run` line but cannot grant
`SYS_ADMIN`.

- One engine per trust domain: one person, or one team that trusts each other with the host.
- In the container when you can, as root with Docker's default `SETUID`, `SETGID` and `SETPCAP` capabilities: the
  engine needs them to drop each op to its unprivileged user.
- Harden it: `--read-only` with a `tmpfs` for `/tmp`, no host folders but the data volume, and outbound network rules.
- To render files you did not write without Docker, use a virtual machine or a separate account.

</details>

## Operations that run your code

Some operations run a program the caller wrote, or a document a program interprets, as the op's user. Give them only
to people who may run programs on the host.

<details>
<summary>Which operations, and what each one runs</summary>

A key that may call any of them can do anything the op's user can do, and a key entry that names no `ops` may call all
of them.

| Family | What runs |
| --- | --- |
| `sandbox.run` | The caller's Python, Node or bash entry. |
| `blender.preview`, `blender.render` | The `.blend` file and, with `params.script`, the caller's Python inside Blender. |
| Blender sessions | Each session call's `exec` Python on the loaded scene. |
| `manim.render` | The caller's Manim scene, which is Python. |
| `sound.patch` | The caller's Pure Data patch, which can read and write files the op's user can. |
| `cad.build` | The caller's build123d script, which is Python. |
| `env.rollout` | The caller's `policy.py`, which is Python, called every control step of the rollout. |
| `chem.run` | With `script`, the caller's Python in the chemistry interpreter (ASE, PySCF, Cantera, pymatgen). |
| `web.capture`, `web.capture.gpu`, `web.snapshot`, `web.pdf` | The caller's page and its scripts in Chrome, which in the image runs without its own sandbox. |
| `glsl.render`, `lottie.render`, `mermaid.render` | The caller's shader, animation or diagram, drawn by a page in Chrome. |
| `typst.compile`, `graphviz.render`, `svg.render` | The caller's document, interpreted by Typst, Graphviz or the SVG renderer. |
| `ffmpeg.run` | FFmpeg with the caller's arguments, within an allowlist of options, formats and filters. |

Pages can reach the network and the host's loopback address.

Every operation that may hand a call's inputs to FFmpeg refuses an input that is a playlist, a concat script, a
manifest or a script naming other files, judged by its first bytes and by its name (`.m3u8`, `.m3u`, `.mpd`,
`.ffconcat`, `.avs`, `.vpy`). The rule covers every operation except two groups. The first four rows above can read
those files anyway. `web.pdf`, `glsl.render`, `lottie.render`, `mermaid.render`, `graphviz.render`, `d2.render`,
`typst.compile` and `svg.render` never hand their inputs to FFmpeg. `web.capture` and `web.snapshot` are covered, because the page's
audio and video go to FFmpeg.

</details>

## Files and links

Treat a signed link like a password until it expires. Do not post links in public.

<details>
<summary>How stored inputs are kept from being changed</summary>

- Each input is stored once per machine under its SHA-256 and checked on every use. Under `pidns` or `user`, an op gets
  it read-only, so no op can change the bytes a later call reads.
- The operations that run your code get private writable copies instead, and afterwards the engine hashes what it
  reads, never trusting a size or time the op could have set.

</details>

## Reporting a problem

Report a security concern privately, through **Report a vulnerability** on the repository's Security tab (see
[SECURITY.md](../SECURITY.md)), with the engine revision, platform and steps to reproduce. Remove keys, signed links and
private assets from the report.

## Reference

### Under the hood

<details>
<summary>For contributors: one call end to end, the receipt, and which file guarantees what</summary>

Paths are repository paths: the engine's Python package is `render/`.

**One call, end to end.** `service.Engine` checks the key and validates the call against the op's row
(`protocol.validate_call`). The dispatcher (`render/dispatcher.py`) answers a repeated idempotency key with the same
call, fsyncs a ledger row, grants a machine or queues the call, and runs the op's command builder once before any
worker starts, so a refusal costs no machine time. The worker (`render/worker/render_worker.py`) hash-checks each
input, runs the tool's argument list (never a shell), uploads the declared outputs and writes `result.json` last.

**The receipt** is `render.result.v2`: the call's state, request and input hashes, and each output's path, SHA-256,
size and signed link. There is no price in the engine; a call's limit is its wall time (`limits.wall_s`).

| File | What it guarantees |
| --- | --- |
| `render/serve.py` | A key is always required; more than one tenant is refused where ops run as the engine's user. |
| `render/verbs.py`, `mcp.py`, `cli.py` | One verb table makes the routes, the MCP tools and the CLI, so a tool answers what its route answers. |
| `render/protocol.py` | The only parser of a call body; every input is bound to its SHA-256. |
| `render/ops.py` | The op row is the single source of routing and of the text agents see. |
| `render/dispatcher.py` | A ledger row is fsynced before anything acts on it, so a restart never starts a call twice. |
| `render/local.py` | Every link is an HMAC under the folder's secret. |
| `render/world.py`, `bundle.py`, `download.py` | Versions are create-only; a download is checked before anything is imported. |
| `render/toolchain.py` | `render setup` downloads pinned files checked against published SHA-256, never with `sudo`. |
| `render/images/` | Every binary and weight carries an SPDX licence; no H.264 or HEVC encoder. |

**What backs these claims.** The maintainers' contract tests (not in this repository) and the install workflow
([what it runs on](first-render.md#what-it-runs-on)). Built but with no recorded run: full example runs against a
self-hosted engine, and the `passlist` acceptance walk.

**Not built yet.** Typed scene operations for 3D applications, rendering across several hosts, a GPU tier, and a
reproducible environment for training agents.

</details>
