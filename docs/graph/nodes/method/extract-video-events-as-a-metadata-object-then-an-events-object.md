# Extract video events as one metadata object then one events object

Method · `method:extract-video-events-as-a-metadata-object-then-an-events-object`

A VLM event-analysis prompt bound to one fixed camera profile must answer with exactly two JSON objects (clip metadata, then an events array) and no prose, so ingestion can parse it mechanically.

- Source: https://github.com/NVIDIA/skills/tree/27b6f9cdf524edaaabdd6a35a7eba42aecd76421/skills/physical-ai-video-data-augmentation
- Also called: VLM event JSON, auto-labeling contract, video event analysis prompt

## When to use

Labelling events in many clips from one fixed camera with a vision-language model.

## Decide

Fix the output shape before wording: two objects, metadata first without events, events second.

## Inputs

A clip, the camera/scene profile, the event vocabulary.

## Method

State the response protocol first (exactly two JSON objects, no wrappers or commentary), then the scene profile (camera position, what fills the frame), then the event categories and their evidence rules. Reject any response that adds text between or around the objects.

## Expected artifact

Per-clip metadata JSON plus an events JSON list.

## Check

Parser accepts both objects; the first has no events key; nothing else in the response.

## Failure clue

Markdown fences or narration around the JSON; events nested inside metadata.

## Provenance

NVIDIA/skills skills/physical-ai-video-data-augmentation/assets/cookbooks/*/auto_labeling/prompts/event_analysis.md @27b6f9c

## Links

- part of [NVIDIA/skills](../repo/nvidia--skills.md) (`repo:nvidia/skills`)
- verifies [JSON](../format/json.md) (`format:json`)
