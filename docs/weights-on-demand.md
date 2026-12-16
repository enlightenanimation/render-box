# Weights pulled on demand

Some models are too large to bake into a worker image. Their weights are named in a manifest, mirrored once into the
engine's own store, and pulled onto a machine the first time a call needs them. Nothing large is in an image, and no
worker ever reaches a publisher: the network wall stays closed.

## The two classes

| Class | Where the weights are | Rule |
| --- | --- | --- |
| In the image | Baked by the image recipes, checked by size and hash at the bake | A set of about 1 GB or less |
| On demand | The engine's weights store, then the machine's disk | Larger sets, each admitted by name |

## One manifest per set

`images/weights/<name>.json`:

```json
{"name": "<name>", "publisher": "...", "licence": "...", "licence_url": "https://...",
 "operations": ["video.x"], "total_bytes": 123,
 "files": [{"path": "model.safetensors", "url": "https://...", "sha256": "<64 hex>", "bytes": 123}]}
```

The hashes and sizes are the publisher's own published values. The bake's preflight (`images/preflight.py`) refuses a
manifest without a hash, a size, a licence or an address, one whose sizes do not add up, and one whose licence line is
non-commercial, research-only or AGPL. The engine learns which operation needs which set from `operations`; the
operation's row gains no field.

A set whose publisher lists no hash is not admitted. Its manifest waits in `images/weights/unpinned/<name>.json` with
`"sha256": "unpinned"`: the engine, the preflight and the mirror step read only `images/weights/*.json`, so the set is
never mirrored and its operation answers `WEIGHTS_NOT_MIRRORED:<name>`. Moved up as it stands, the preflight refuses
it. To admit it, a build fetches the file once, writes its SHA-256 into the manifest and moves the manifest up.

## The path of a file

1. **Mirror, once, at the remote build.** `images/mirror_weights.py` runs on the build machine after the ML step. For
   each file it skips what the store holds, else fetches from the publisher, checks size and sha256, and uploads it as
   `weights/sha256/<sha256>` in the store the engine already has. A wrong file is never uploaded.
2. **Refuse early.** A call of an operation whose set is not whole in the store is refused before any machine starts:
   `OP_NOT_ALLOWED`, with `WEIGHTS_NOT_MIRRORED:<name>` in its message.
3. **Carry links.** When the engine dispatches the call, the worker's call carries a signed read link for each file
   (`weights`: `{set, path, sha256, bytes, url}`), valid for that attempt.
4. **Pull, check, keep.** The worker's driver puts each set in the machine's cache folder before the operation starts
   (`worker/weights.py`): a file is written under another name, checked by size and sha256, then renamed into place.
   Two calls asking at once pull once. Later calls on that machine find the files and a record of what was checked,
   so they do not hash gigabytes again.
5. **Use.** The operation reaches the folder through its own `_weights_dir(name)`, which calls `weights.ensure(name)`.
   If the set is not there it answers `WEIGHTS_NOT_MIRRORED:<name>`.

## Settings on a worker

| Setting | Default | Meaning |
| --- | --- | --- |
| `RENDER_WEIGHTS_DEST` | none | At a GPU image bake: the store the sets are mirrored to, `gs://<bucket>/<container>`. With a manifest present and this unset, the bake prints one loud line (`WEIGHTS NOT MIRRORED`), skips the mirror and leaves every set unmirrored, so their operations keep refusing `WEIGHTS_NOT_MIRRORED` |
| `RENDER_WEIGHTS_BUILDER_ACCOUNT` | none | At a GPU image bake: the service account the builder runs as to write the mirror. Unset while the store is named, the bake refuses before any machine |
| `RENDER_WEIGHTS_DIR` | `/work/weights` | The cache folder, on the machine's scratch disk |
| `RENDER_WEIGHTS_BUDGET_BYTES` | 64 GiB | The disk budget; before a pull, the sets used longest ago are dropped until the new one fits. A set a running call holds is never dropped |

## What a caller sees

The operation's row in the listing carries `weights`: the sets with their licences and sizes, whether they are
mirrored on this engine, and `first_call_pull_bytes`, the bytes the first call on a fresh machine also pulls before it
runs. A quote for the operation says the same. The receipt's `bytes_in` counts what a call actually pulled.

## What is proven where

The bake runs no case of these operations: no bake holds their weights. A live call on a real machine, after the set
is mirrored, is what proves an operation, its first-call pull time and its warm-call time.
