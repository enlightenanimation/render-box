# Shared helpers for the example drivers

`client.py` holds what every example's `build.py` needs and nothing specific to one tutorial. Standard library only.

| Name | What it does |
| --- | --- |
| `Report(out, prefix)` | The run's folder, steps, calls and downloaded files. `step(name, fn)` records PASS, FAIL (a `Fail`) or SKIP (a `Skip`, with its reason); `need(...)` reads what an earlier step left in `have`; `finish(title, schema)` writes `summary.md`, `report.json` and `files/SHA256SUMS`, signed links removed. |
| `Client(label, url, key, report)` | One engine and one key: `upload`, `body` (a `render.call.v2` with an idempotency key), `start`, `wait` (keeps the receipt), `run`, `take` (downloads one output and checks its size and SHA-256), `one`, `verify` (`media.verify`), and worlds: `world_create`, `world_change`, `world_matches`, `export`. |
| `Batch` (`client.batch()`) | The scheduler every call goes through (`run` and `wait` use one of their own). It reads the engine's `host.machines` and each op's `seats`, keeps no more calls in flight than the engine runs, starts cheaper calls first (`Client.cost`, or `cost=`), waits for each until its wall (`limits.wall_s` or the op's `wall_s_max`) plus the engine's one-hour line has passed, and sends a call answered `RENDER_CAPACITY_FULL` again (at most 3 times, under a fresh idempotency key) once the batch's calls in flight have settled. `add`, `add_body`, `adopt` (a call a check already started), `run`, then `done`, `failed` and `records`. Run quick negative checks before adding long renders, so they never wait behind one. |
| `connect(report, args, ops)` | The first engine, checked: `/health` answers and every op the plan needs is available. |
| `engine_args(parser)`, `key_from(...)` | The flags every driver takes (`--url`, `--tenants-file`, `--second-url`, `--out`, `--run`, ...), and the key from a tenants file or a variable. The key is never printed. |
| `Picture`, `decode_png`, `png_facts`, `changed_pixels`, `colour_near`, `psnr` | Read PNGs without a library: pixels, sizes, alpha coverage, how two pictures differ. |
| `wav_facts`, `wav_window`, `wav_envelope`, `onset`, `click_at`, `region_edges` | Read PCM WAVs: format, sample windows, where a click or a sound region starts and ends. |
| `world_sources`, `frames_of` | A tutorial's `world/` sources (without `compiled/` and caches); a frame op's outputs by frame number. |
| `pdf_facts`, `pdf_title` | A PDF's pages (and words with `pypdf`), and its document title read from the bytes. |
| `gzip_gate(raw, export, name)` | Packs a world export as `.rwb.gz` with `render/download.py` and proves the pack contract and each named refusal. |
| `second_engine_fresh`, `import_into` | Checks a second engine is fresh, then imports the `.rwb.gz` there and compares versions, file hashes and the content fingerprint. |
| `outputs_of`, `item_outputs`, `as_input` | Read a call record's outputs, per item, and name an output as the next call's input. |
| `Client.role`, `by_role`, `staged`, `fill_args` | Pick a call's output by its role from the record (`out/capture` answers `out/capture.mp4` on the hosted engine and `out/capture.webm` on the open image; none or several fail, listing what came back), stage it as `<stem><its own extension>`, and put that name into a compiled argument list's `{placeholder}` at build time, so compiled files never depend on the image. |
| `Client.host_wall` | On a local engine with fewer vCPUs than the hosted 16, every call's `limits.wall_s` is its op's default wall times 16 / vCPUs, at most the op's ceiling (`--wall` overrides it). |

`scanfilm.py` is the whole driver of the photoreal films (every film whose `build.py` imports it): it fetches the pinned scans and
recordings, runs the kit, bake, frames, sound and finish stages for both versions, reuses every stage whose inputs did
not change, builds one frame of each shot the edit does not reach from both versions and compares the scenes, and lands,
exports and imports the world. `film/` holds what those films share inside Blender and in the mix.

A driver puts this folder's parent on `sys.path` and imports `from common.client import ...`; see
`one-day-of-tides/build.py`. The HTTP client underneath is the engine's own `render/ci/first_render.py`.
