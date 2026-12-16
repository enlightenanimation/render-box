# Parse screenplay title metadata separately from screenplay action

Method · `method:parse-screenplay-title-metadata-separately-from-screenplay-action`

A printed cover and the opening action can both be plain text but serve different purposes in a render workflow.

- Source: docs/methods-pipeline-packaging.md#parse-screenplay-title-metadata-separately-from-screenplay-action
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-pipeline-packaging.md#parse-screenplay-title-metadata-separately-from-screenplay-action)

## Decide

Parse title-page metadata before building playable dialogue or staging cues. Keep role names and first scene headings explicit.

## Expected artifact

The cover changes and the first scene and audible text remain identical. The notes keep their metadata purpose.

## Check

Add a production note to the title page of a two-scene script and compare scene extraction before and after the cover edit.

## Provenance

[Pinned upstream reference](https://github.com/nyousefi/Fountain/blob/c09b65e9d4bf6cb1c672501f793b9b3f2becd452/README.markdown#L41) · [Upstream terms](https://github.com/nyousefi/Fountain/blob/c09b65e9d4bf6cb1c672501f793b9b3f2becd452/LICENSE#L3) (MIT).
