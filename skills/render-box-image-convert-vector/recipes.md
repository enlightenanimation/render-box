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

## Before and after, side by side, for a model to look at

```json
{"schema": "render.call.v2", "op": "image.sheet", "op_version": 1,
 "params": {"images": ["shot-03-v1.png", "shot-03-v2.png"], "labels": ["before", "after try 2"],
            "mode": "pairs", "cell": 512, "format": "jpeg"},
 "inputs": [{"name": "shot-03-v1.png"}, {"name": "shot-03-v2.png"}],
 "idempotency_key": "sheet-shot-03-0002"}
```

One `sheet.jpg` and one `sheet.json`. Each entry of `cells` in the JSON names its `input` and `label`; its `picture`
box must sit inside its `box`, and the sheet's `width` and `height` must match the picture's.
