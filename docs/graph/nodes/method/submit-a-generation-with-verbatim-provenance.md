# Submit a generation with verbatim provenance

Method · `method:submit-a-generation-with-verbatim-provenance`

Share generated art with a record of how it was made (prompts as sent, model, plugin version, validate output, optional benchmark scoring), schema-checked before a pull request, after asking consent once.

- Source: https://github.com/with-pebbly/aseprite-ai-artist/blob/cd1bd2fa812b7bd2bdfb02c90462d986a33745f8/skills/submit/SKILL.md
- First published 2026-09-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/with-pebbly/aseprite-ai-artist)
- Also called: gallery submission, generation.yaml, provenance record

## When to use

Publishing agent-made assets to a gallery or benchmark.

## Decide

Record what happened, not a tidied version; stop if the tool is not ready or the work is unreviewed.

## Inputs

Reviewed sprite, exact prompts, model and versions.

## Method

Check preflight, review, gh auth; ask consent before forking and pushing; export files; write the record verbatim; run the schema checker; open the pull request.

## Expected artifact

Pull request with files and a passing record.

## Check

Schema check passes; prompts match the session verbatim.

## Failure clue

Prompts paraphrased; interventions omitted, so benchmark comparisons are wrong.

## Provenance

github.com/with-pebbly/aseprite-ai-artist skills/submit

## Links

- part of [Aseprite AI Artist](../repo/with-pebbly--aseprite-ai-artist.md) (`repo:with-pebbly/aseprite-ai-artist`): method:submit-a-generation-with-verbatim-provenance provenance names 'with pebbly aseprite ai artist'
