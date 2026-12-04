# Image recipes

The bodies are in the shape `call_start` takes, checked against the ops' parameter tables, not rendered. Read each
op's `op_version` from `ops_list` first. Each input also carries `url`, `sha256` and `bytes` (see `render-box`).

## A thumbnail ladder with a size check

```json
{"schema": "render.call.v2", "op": "image.convert", "op_version": 2,
 "params": {"image": "hero.png", "format": "webp", "quality": 82},
 "items": [{"width": 256}, {"width": 512}, {"width": 1024}],
 "inputs": [{"name": "hero.png"}],
 "idempotency_key": "ladder-0001"}
```

Three outputs, one `image.webp` per item, each in its item's folder. Name each output as an input to one `media.probe`
call and read the width in that file's `streams` in `out/probe.json`: it must equal the width you asked for, because a width alone keeps the aspect.

## SVG to PNG at twice the size

```json
{"schema": "render.call.v2", "op": "svg.render", "op_version": 1,
 "params": {"svg": "logo.svg", "zoom": 2},
 "inputs": [{"name": "logo.svg"}],
 "idempotency_key": "logo-png-0001"}
```
