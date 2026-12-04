# Document and diagram recipes

One call body, in the shape `call_start` takes. Copy it, send `report.typ` and `fig.png` as inputs, and read the
`op_version` from `ops_list` first. The body has been checked against the op's parameter table, not rendered.

## A two-page report with one picture

`report.typ`:

```typst
#set page(paper: "a4", margin: 2cm)
= Quarterly check
Everything below was measured, not estimated.
#figure(image("fig.png", width: 80%), caption: [One picture, sent as an input.])
#pagebreak()
= Second page
A table:
#table(columns: 2, [Item], [Count], [Frames], [240])
```

Call:

```json
{"schema": "render.call.v2", "op": "typst.compile", "op_version": 1,
 "params": {"document": "report.typ", "format": "pdf"},
 "inputs": [{"name": "report.typ"}, {"name": "fig.png"}],
 "idempotency_key": "report-0001"}
```

Each input also carries its `url`, `sha256` and `bytes` (see `render-box`, section 2). The answer's one output is
`out/document.pdf`. For page pictures set `"format": "png"` and `"ppi": 144`: the outputs are one `out/page-NN.png`
a page; read their exact names from the record.
