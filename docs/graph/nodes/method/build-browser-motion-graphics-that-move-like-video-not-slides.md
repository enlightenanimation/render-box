# Build browser motion graphics that move like video, not slides

Method · `method:build-browser-motion-graphics-that-move-like-video-not-slides`

Write promo, opener or explainer motion graphics as one HTML file with GSAP where scenes change because the camera or world moves, with at most two text levels per scene, then export frames to MP4.

- Also called: GSAP promo video, cinematic web animation, explainer animation, kinetic typography, not PowerPoint

## When to use

Someone asks for a promo, intro, bumper or explainer built in the browser and rendered to video.

## Decide

Keep one visual through-line (a continuous subject or one world the camera travels); 3-5 elements per scene entering per phrase.

## Inputs

Script or voiceover; aspect (16:9 or 9:16); brand assets.

## Method

Build one self-playing file with no visible player (debug scrub only by URL flag). Move between scenes by camera moves, whips or push-throughs, not by fading sections. Limit text tiers per scene to two. Sync to voiceover pauses detected by silencedetect or a browser tool. Export frames with a headless browser and join with ffmpeg.

## Expected artifact

index.html that autoplays and loops, plus an MP4 export.

## Check

Run the structural anti-slide checks on the code; scrub key seconds with the debug panel.

## Failure clue

Three or more sections toggled by opacity, full-bleed photos swapped with no shared world, eyebrow plus title plus body on each scene.

## Provenance

bangtutorial/bang-motion SKILL.md v1.19.0

## Links

- part of [Bang Motion](../repo/bangtutorial--bang-motion.md) (`repo:bangtutorial/bang-motion`)
- uses [HTML](../format/html.md) (`format:html`)
- uses [MP4](../format/mp4.md) (`format:mp4`)
- uses [GSAP](../repo/greensock--gsap.md) (`repo:greensock/gsap`)
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
- uses [Anti-slide-deck structural check](../verifier/anti-slide-deck-structural-check.md) (`verifier:anti-slide-deck-structural-check`)

## Linked from

- [Direct a one-shape UI launch film as a pure function of time on a beat grid](direct-a-one-shape-ui-launch-film-as-a-pure-function-of-time-on-a-beat-grid.md) (`method:direct-a-one-shape-ui-launch-film-as-a-pure-function-of-time-on-a-beat-grid`) alternative to this
- [Anti-slide-deck structural check](../verifier/anti-slide-deck-structural-check.md) (`verifier:anti-slide-deck-structural-check`) verifies this
