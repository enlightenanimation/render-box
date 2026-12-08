# Loop a telephoto flat-to-3D dolly zoom with hidden depth swaps

Method · `method:loop-a-telephoto-flat-to-3d-dolly-zoom-with-hidden-depth-swaps`

Render a line-art 3D scene through a very long lens so it reads as a flat drawing, then dolly-zoom it open into deep perspective and swing to corner views, moving objects in depth only while the view is flat so the reveal surprises, and loop seamlessly.

- Also called: dolly zoom loop, flat to 3d, perspective illusion, telephoto illusion, three.js line art

## When to use

An optical-illusion or flat-to-3D looping video of a place is requested.

## Decide

Start from the closest template and replace only the scene section; fix on stills and half-size previews; render full quality once.

## Inputs

Place reference, template scene, timeline.

## Method

Build the scene with ink lines, two-tone shading and hatched shadows; set the camera at about 2 degrees field of view from far away; keyframe dolly zooms that hold subject size while widening; add corner swings that start flat; schedule depth swaps inside flat holds; render stills at key times, a half-size preview, then final; run motion and blink checks.

## Expected artifact

A seamless loop MP4.

## Check

Subject size constant through each dolly; loop seam invisible; no swap visible while the view has depth.

## Failure clue

Depth swaps visible during perspective, popping at the loop point.

## Provenance

vibe-motion/skills perspective-illusion/SKILL.md

## Links

- part of [Vibe Motion Skills](../repo/vibe-motion--skills.md) (`repo:vibe-motion/skills`)
- requires [Playwright](../tool/playwright.md) (`tool:playwright`)
- requires [three](../tool/three.md) (`tool:three`)
- uses [MP4](../format/mp4.md) (`format:mp4`)
