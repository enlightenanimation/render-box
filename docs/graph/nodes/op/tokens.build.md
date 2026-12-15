# tokens.build

Render Box operation · `op:tokens.build`

One design-token file (.json: W3C design tokens with $value and $type, or Style Dictionary's own value; references such as {color.brand.primary} are resolved) to one file a platform with Style Dictionary 5.8.0 (Apache-2.0): platforms...

- Source: ops.py (OPS['tokens.build'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: Style Dictionary, design tokens to code, tokens.build, 设计令牌导出
- 'style dictionary' also names, in rank order: `repo:style-dictionary/style-dictionary`, `tool:style-dictionary`

## Guidance

One design-token file (.json: W3C design tokens with $value and $type, or Style Dictionary's own value; references such as {color.brand.primary} are resolved) to one file a platform with Style Dictionary 5.8.0 (Apache-2.0): platforms from css (out/css/variables.css), scss (out/scss/_variables.scss), js (out/js/tokens.js), ios-swift (out/ios/Tokens.swift, class Tokens), android (out/android/tokens.xml) and compose (out/compose/Tokens.kt); default css, js, ios-swift and android. out/tokens-report.json counts each file's declarations against the tokens: a file that misses a token or writes one twice fails the call. It also warns, without failing, where the native platforms go wrong silently: a px size is read as rem and multiplied by 16 (4px becomes 64dp), so write native sizes in rem; a duration or font stack has no Swift or Kotlin literal and is written bare. A broken reference fails the build. Check the CSS against a page with measure.tokens. Best for one source of design tokens shipped to web, iOS and Android. Not for checking a page's styles against tokens: use measure.tokens. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for one design-token file turned into CSS, SCSS, JS and app variables. Not for drawing the screens themselves: use web.capture.

## Choice

- Best for: one design-token file turned into CSS, SCSS, JS and app variables
- Not for: drawing the screens themselves
- Instead: `web.capture`
- Costs: cpu on cpu, start 45.0 s, 4 s per call (estimate)
- Limits: wall 300 s
- Evidence (best_for, row): ops.py OPS['tokens.build'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['tokens.build'] params and guidance
- Evidence (instead, row): ops.py OPS['web.capture'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Linked from

- [render-box-ui-screen-and-design-system](../skill/render-box-ui-screen-and-design-system.md) (`skill:render-box-ui-screen-and-design-system`) uses this
- [style-dictionary](../tool/style-dictionary.md) (`tool:style-dictionary`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Style Dictionary README](https://github.com/style-dictionary/style-dictionary) · Reviewed 2026-12-14 · tokens.build: define once, export to iOS, Android, CSS, JS and more; Apache-2.0
  **Limit** · The newer W3C dimension object of value and unit was not handled when it was reported.
- [Unexpected output for dimension tokens](https://github.com/style-dictionary/style-dictionary/issues/1398) · Reviewed 2026-12-14 · tokens.build: object-form dimensions not yet supported
  **Limit** · The newer W3C dimension object of value and unit was not handled when it was reported.
- [Reference not added to border and shadow token](https://github.com/style-dictionary/style-dictionary/issues/1415) · Reviewed 2026-12-14 · tokens.build: a limitation of outputReferences for object values
  **Limit** · The newer W3C dimension object of value and unit was not handled when it was reported.
