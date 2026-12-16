# Separate style, identity and first-frame references for shot prompts

Method · `method:separate-style-identity-and-first-frame-references-for-shot-prompts`

Give the video model three distinct jobs of reference: style (drawing, light), identity (role, wardrobe, props) and first frame (this shot's camera, place and incoming pose); continue a shot from the last frame that stays in the edit.

- Source: https://github.com/kadobot/comfyui-h3-continuity-studio/blob/acb407ee6e223e92c61f5e73d703f41c550c6c88/skills/h3-continuity-references/SKILL.md
- First published 2026-11-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/KadoBOT/ComfyUI-H3-Continuity-Studio)
- Also called: first frame continuation, reference image roles, shot continuity
- 'reference image roles' also names, in rank order: `method:scope-reference-images-by-role-in-asset-sheet-prompts`

## When to use

Multi-shot generated films where references are mixed up or continuity breaks.

## Decide

Pick each reference by its job; for continuation use the last retained frame, not the last generated one.

## Inputs

Style example, approved character refs, previous retained clip.

## Method

Resolve and open the reference files; run a reference check; build prompts that state each reference's role; generate low-resolution tests first; accept on actual output; bound retries.

## Expected artifact

Shot prompts with labelled references and a continuity chain.

## Check

Reviewer compares each output to its references; continuity at cut points.

## Failure clue

Style reference changes the character's identity; jumps at cuts from using a trimmed-away frame.

## Provenance

kaomei/stickman-video-director references/a6-reference-prompts.md; omni-flash-prompt-contract.md

## Links

- part of [H3 Continuity Studio](../repo/kadobot--comfyui-h3-continuity-studio.md) (`repo:kadobot/comfyui-h3-continuity-studio`): graph-locators.json: definition read in kadobot/comfyui-h3-continuity-studio at acb407ee6e223e92c61f5e73d703f41c550c6c88, skills/h3-continuity-references/SKILL.md
- part of [stickman-video-director](../repo/kaomei--stickman-video-director.md) (`repo:kaomei/stickman-video-director`): method:separate-style-identity-and-first-frame-references-for-shot-prompts provenance names 'kaomei stickman video director'
