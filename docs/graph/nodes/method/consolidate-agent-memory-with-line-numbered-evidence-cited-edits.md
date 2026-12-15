# Consolidate agent memory with line-numbered evidence-cited edits

Method · `method:consolidate-agent-memory-with-line-numbered-evidence-cited-edits`

Raw activity events become per-surface Markdown memory and then a cross-surface summary through JSON edit ops (replace, delete, insert) on a numbered view; every added line cites source refs, an audit pass re-checks lines against full sources, dedup may only merge or delete.

- Source: https://github.com/hkuds/deeptutor/blob/2f3eada2f7e756d8ff1efa0045722357b6ecd3a6/deeptutor/services/memory/consolidator/__init__.py
- First published 2025-12-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/DeepTutor)
- Also called: agent long-term memory, evidence cited memory, memory audit, memory consolidation, memory dedup
- 'memory consolidation' also names, in rank order: `method:extract-and-consolidate-durable-agent-memories`

## When to use

An agent keeps memory across sessions and the memory drifts, duplicates or states unsupported facts.

## Decide

Separate surfaces with their own focus and sections; edits not rewrites; no absolutist wording; an empty edit list when nothing needs changing.

## Inputs

Current memory document as a numbered view, source entities with ids, surface focus.

## Method

Update pass proposes ops with refs and <=240-char text; audit pass shows each line with its full source and fixes factual errors; dedup pass merges near-duplicates keeping the better line with the union of refs and deletes the rest; apply ops by line number.

## Expected artifact

Per-surface memory Markdown with ref anchors and a summary document.

## Check

Every replace/insert cites refs present in the input; audit finds no unsupported lines; memory evaluation example scores recall.

## Failure clue

Ops without refs, churn when nothing changed, the summary absorbing per-turn chatter.

## Provenance

HKUDS/DeepTutor@2f3eada2 deeptutor/services/memory/consolidator/prompts/en/*.yaml; examples/memory_evaluation

## Links

- part of [DeepTutor](../repo/hkuds--deeptutor.md) (`repo:hkuds/deeptutor`): method:consolidate-agent-memory-with-line-numbered-evidence-cited-edits provenance names 'hkuds deeptutor'
