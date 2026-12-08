# Render a film as a deterministic page function of time

Method · `method:render-a-film-as-a-deterministic-page-function-of-time`

Each film is one HTML page exposing duration, a pure render(t), a ready flag, sound events and visible texts, so a headless browser can capture any frame and checks can read the same page.

- Also called: headless browser film, render(t) page contract, window.render

## When to use

Building video from code (canvas, SVG, three.js) that must render identically offline and be checkable.

## Decide

Make the picture a pure function of time; export events and on-screen text from the page instead of keeping them in separate files.

## Inputs

Drawing code, fonts and images, a timeline of sections and hits.

## Method

Expose DUR, render(t) with no hidden state, READY after assets load, EV as [{t,type}] for the mixer, TEXTS(t) giving every visible string with its box; capture frames by seeking t, never by real-time playback; one build.sh renders, mixes and muxes.

## Expected artifact

A frame sequence or mp4 that re-renders byte-identically from the same source.

## Check

Render the same t twice and diff; sample stills at chosen times; feed TEXTS to a reading-time check and EV to the mixer.

## Failure clue

Frames depend on previous frames or wall clock; effects drift after a camera move because world-to-screen is computed in two places.

## Provenance

github.com/lemomo-ai/lemo-opuscar @439b98af (AGENTS.md, DIRECTOR.md, TECHNIQUE.md, styles/*/demo) TECHNIQUE.md section 2

## Links

- alternative to [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): same idea of a seekable HTML page captured frame by frame; this contract adds event and text exports for mixing and reading checks
- part of [lemo-opuscar](../repo/lemomo-ai--lemo-opuscar.md) (`repo:lemomo-ai/lemo-opuscar`)
- uses [web.capture](../op/web.capture.md) (`op:web.capture`)
- uses [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`)

## Linked from

- [Make an educational film in a named template, checked against golden stills](make-an-educational-film-in-a-named-template-checked-against-golden-stills.md) (`method:make-an-educational-film-in-a-named-template-checked-against-golden-stills`) alternative to this
- [Write a film as an HTML timeline of clip tracks](write-a-film-as-an-html-timeline-of-clip-tracks.md) (`method:write-a-film-as-an-html-timeline-of-clip-tracks`) alternative to this
- [Lemo-Opuscar film style library](../project/lemo-opuscar-style-library.md) (`project:lemo-opuscar-style-library`) uses this
- [Camera path jerk and early-reveal check](../verifier/camera-path-jerk-and-early-reveal-check.md) (`verifier:camera-path-jerk-and-early-reveal-check`) verifies this
- [On-screen text reading-time check](../verifier/on-screen-text-reading-time.md) (`verifier:on-screen-text-reading-time`) verifies this
- [Same t, same picture engine suite](../verifier/same-t-same-picture-engine-suite.md) (`verifier:same-t-same-picture-engine-suite`) verifies this
