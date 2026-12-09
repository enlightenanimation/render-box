# Author a motion graphic as scoped HTML plus a seeked GSAP timeline

Method · `method:author-a-motion-graphic-as-scoped-html-plus-a-seeked-gsap-timeline`

Have the model write one motion graphic as scoped HTML and CSS plus statements on a paused GSAP timeline that the renderer seeks frame by frame, inside a closed runtime; bake anything else to alpha video.

- Also called: GSAP timeline, HTML overlay, deterministic animation, motion graphic generation

## When to use

An LLM must produce an editable animated overlay for a video edit that renders identically every time.

## Decide

Allow only HTML, CSS, inline SVG and GSAP on a given paused timeline; route 3D, particles, charts libraries or shaders to an outside render baked as transparent video.

## Inputs

Box size and backdrop description; duration and spoken beats; theme tokens; brand and user choices.

## Method

Output inner HTML with one local style block, then timeline body statements in local time on the provided timeline, then an editable-properties schema. No timers, random or clock reads. Pick the surface strategy from the backdrop instead of defaulting to a card. Resolve style conflicts in order: latest user instruction, manual project controls, brand, theme; use theme tokens rather than new palettes. Lint rejects scripts, canvas, iframes, imports and fetch.

## Expected artifact

Three fenced blocks (html, js, json) rendering one deterministic component.

## Check

Lint passes; seeking the timeline to the same time twice gives identical pixels; text contrast holds on the stated backdrop.

## Failure clue

Lint rejection for CDN libraries, gsap.from flashes at time zero, theme defaults overriding newer user choices.

## Provenance

pireel/pireel packages/studio-engine/src/prompts/{block-system.ts,fragment-contract.ts,active-theme.ts,theme-brief.ts}

## Links

- part of [pireel](../repo/pireel--pireel.md) (`repo:pireel/pireel`)
- uses [HTML](../format/html.md) (`format:html`)
- uses [webm](../format/webm.md) (`format:webm`)
- uses [GSAP](../repo/greensock--gsap.md) (`repo:greensock/gsap`)
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`)

## Linked from

- [Choose a scene transition by how the two scenes relate](choose-a-scene-transition-by-how-the-two-scenes-relate.md) (`method:choose-a-scene-transition-by-how-the-two-scenes-relate`) uses this
- [Gate a beginner video build through interview, storyboard and preflight](gate-a-beginner-video-build-through-interview-storyboard-and-preflight.md) (`method:gate-a-beginner-video-build-through-interview-storyboard-and-preflight`) uses this
- [Recreate a reference video as an editable motion project from a timed decision table](recreate-a-reference-video-as-an-editable-motion-project-from-a-timed-decision-table.md) (`method:recreate-a-reference-video-as-an-editable-motion-project-from-a-timed-decision-table`) alternative to this
- [Write a tagged brief for a code-rendered motion video](write-a-tagged-brief-for-a-code-rendered-motion-video.md) (`method:write-a-tagged-brief-for-a-code-rendered-motion-video`) alternative to this
