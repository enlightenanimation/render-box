# Run idea-to-video as an artifact DAG with approval gates

Method · `method:run-idea-to-video-as-an-artifact-dag-with-approval-gates`

Drive idea, script or novel to video through a fixed DAG (brief, characters, script, storyboard, shots, camera tree, frame prompts, keyframes, clips, final) stored under one session folder, with separate approvals for plan and paid render.

- Source: https://github.com/HKUDS/ViMax/blob/6427c3b916fb27acdf923e65199b40914853bc15/prompts/workflow.md
- First published 2025-03-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/ViMax)
- Also called: idea2video, multi-agent video pipeline, script2video

## When to use

An agent must make a multi-shot video from an idea or script.

## Decide

Treat the session folder as the only artifact authority; ask approval once for the plan and again before any paid render.

## Inputs

Idea or script; provider config.

## Method

Confirm workflow and source; plan with explicit confirmation; let each DAG stage write its artifact; show storyboard paths; on separate approval render; claim progress only from tool results.

## Expected artifact

Session folder with every stage artifact and final video.

## Check

Every stage file present; status reported from tool output.

## Failure clue

Agent claiming a render started without proof; artifacts written outside the session.

## Provenance

HKUDS/ViMax prompts/workflow.md, prompts/agent.md, integrations/vimax/skills/create-video/SKILL.md

## Links

- part of [ViMax](../repo/hkuds--vimax.md) (`repo:hkuds/vimax`): method:run-idea-to-video-as-an-artifact-dag-with-approval-gates provenance names 'hkuds vimax'
