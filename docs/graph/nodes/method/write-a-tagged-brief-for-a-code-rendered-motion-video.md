# Write a tagged brief for a code-rendered motion video

Method · `method:write-a-tagged-brief-for-a-code-rendered-motion-video`

Structure a one-file HTML motion video request as tagged blocks: inputs to ask for, direction with explicit bans, a beat-grid structure, a numbered build recipe (time-pure seek function, closed-form springs, beat analysis, subframe render), gotchas, and a start step that shows the plan before code.

- Source: https://github.com/guanmo-ai/awesome-ai-motion/blob/8c6f51d9a4d3ee7be573cc2bcfc065bdd33ae7df/prompts/2103273003555402193.txt
- First published 2026-09-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/guanmo-ai/awesome-ai-motion)
- Also called: inputs direction build gotchas, motion graphics prompt template, one html video prompt

## When to use

Asking a coding model for a UI-motion, explainer or showreel video built in code.

## Decide

Every visual is a pure function of time; ban named clichés explicitly; preview one frame per beat before the full render.

## Inputs

Product facts, UI states, accent colour, a licensed song.

## Method

Ask for inputs; state direction and bans; lay states on a BPM grid; build with seek(t) computing all styles, each retarget adding its own closed-form spring term; detect beats from the song and place sounds on measured peaks; render subframes with a headless browser and blend for motion blur; render one frame per beat to check; make the last frame equal the first for loops.

## Expected artifact

One HTML file and an MP4 synced to the music.

## Check

Per-beat stills read cleanly; loop seam invisible; sounds land on peaks.

## Failure clue

Blurry text from will-change under camera scale; overlapping swap text; stutter at the loop point.

## Provenance

guanmo-ai/awesome-ai-motion prompts/2103273003555402193.txt, 2102554209166000267.txt, 2103483957266268381.txt, 2103499977632997524.txt, 2103742861971726495.txt

## Links

- part of [awesome-ai-motion](../repo/guanmo-ai--awesome-ai-motion.md) (`repo:guanmo-ai/awesome-ai-motion`): method:write-a-tagged-brief-for-a-code-rendered-motion-video provenance names 'guanmo ai awesome ai motion'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in guanmo-ai/awesome-ai-motion at 8c6f51d9a4d3: prompts/2102554209166000267.txt names 'ffmpeg'
