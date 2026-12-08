# Hand off a code-made cut as an editable editor draft

Method · `method:hand-off-a-code-made-cut-as-an-editable-nle-draft`

After an agent assembles an edit in code, write it as a project file a human editor opens (CapCut draft, OTIO) so small fixes happen without a full re-render.

- Also called: capcut draft export, otio handoff

## When to use

A generated cut needs manual tweaks to layers, captions or timing.

## Decide

Export a layered draft rather than only a flat MP4.

## Inputs

Timeline of clips, captions, transitions and effects with timings.

## Method

1. Keep the edit as a timeline structure. 2. Write it with a draft library or OTIO. 3. Copy media where the editor expects it. 4. Open and fix by hand; export final.

## Expected artifact

Editor draft whose layers match the code timeline.

## Check

Rendered draft matches the code render frame for frame before manual edits.

## Failure clue

Draft fails to open after an editor update: the format version or encryption changed.

## Provenance

post:2116164468015337516; repo:yeje-cpu/easy-jianying

## Links

- uses [JianYing / CapCut](../tool/jianying-capcut.md) (`tool:jianying-capcut`)
- uses [opentimelineio](../tool/opentimelineio.md) (`tool:opentimelineio`)

## Linked from

- [Edit video by patching a project file with live preview](edit-video-by-patching-a-project-file-with-live-preview.md) (`method:edit-video-by-patching-a-project-file-with-live-preview`) alternative to this
- [Rough-cut a talking head with rules, then agent sentence edits](rough-cut-talking-head-with-rules-then-agent-sentence-edits.md) (`method:rough-cut-talking-head-with-rules-then-agent-sentence-edits`) implements this
- [easy-jianying](../repo/yeje-cpu--easy-jianying.md) (`repo:yeje-cpu/easy-jianying`) implements this
