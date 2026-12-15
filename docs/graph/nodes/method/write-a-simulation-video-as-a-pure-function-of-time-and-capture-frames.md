# Write a simulation video as a pure function of time and capture frames

Method · `method:write-a-simulation-video-as-a-pure-function-of-time-and-capture-frames`

For particles, agents or 3D machines, write one HTML page whose render(t) depends only on time and capture it frame by frame to a fixed-rate video.

- Source: https://github.com/whaleyxbt/claude-motion/blob/6f80380b91858dad66524a5b34e027dad656d538/.claude/skills/web-sims/SKILL.md
- First published 2026-09-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/whaleyxbt/claude-motion)
- Also called: deterministic web capture, render(t)

## When to use

The idea is a simulation or 3D object rather than text and UI motion.

## Decide

Use a page with render(t) instead of React motion graphics.

## Inputs

Idea, length, format (e.g. 4:5, 60 fps).

## Method

Agree hero moment and length; write page with seeded state and render(t); capture each frame at t=i/fps; encode.

## Expected artifact

Fixed-rate MP4.

## Check

Re-capture gives identical frames; contact sheets at key times.

## Failure clue

Real-time clocks or unseeded randomness making frames differ.

## Provenance

whaleyxbt/claude-motion .claude/skills/web-sims/SKILL.md

## Links

- part of [claude-motion](../repo/whaleyxbt--claude-motion.md) (`repo:whaleyxbt/claude-motion`): method:write-a-simulation-video-as-a-pure-function-of-time-and-capture-frames provenance names 'whaleyxbt claude motion'
- uses [HTML](../format/html.md) (`format:html`): method:write-a-simulation-video-as-a-pure-function-of-time-and-capture-frames summary names 'html'
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): read in whaleyxbt/claude-motion at 6f80380b9185: .claude/skills/web-sims/SKILL.md names 'three', which op:web.capture runs (tool:three)
