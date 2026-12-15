# Write a film as an HTML timeline of clip tracks

Method · `method:write-a-film-as-an-html-timeline-of-clip-tracks`

Represent an edit as one HTML file: each section is a track, each media or page element a clip with source in/out, start time, CSS position and CSS keyframe motion; shots are separate pure-of-t pages so a person can trim and reorder them in an editor.

- Source: https://github.com/openfilm/openfilm/blob/c856eb855f1bf31e8184e32a2bbcd857985f645a/plugins/film/skills/film/SKILL.md
- First published 2026-10-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/openfilm/openfilm)
- Also called: code video editor, film.html, html video timeline, openfilm
- 'openfilm' also names, in rank order: `repo:openfilm/openfilm`

## When to use

An agent and a person co-edit a video where shots are code and media.

## Decide

Append whole clips with the tool; write the HTML directly for placement, trims, layering and timing; transitions as each shot's way in and out on its own track; dissolves as linked split clips.

## Inputs

Media files, shot pages with a frame(t) function, the timeline file.

## Method

Read the file right before changing it; put a new clip on a free track holding similar clips; use #t=in,out trims instead of re-encoding; move clips with translate, scale and rotate keyframes timed from clip start; set speed only through the attribute; keep fades and volume curves as overrides; never cut or crop media into new files.

## Expected artifact

A timeline HTML file plus pages that render to video.

## Check

Every page draws the same picture for the same t; the editor shows each change.

## Failure clue

Re-encoding media to trim or speed it; transform or left/top animation fighting the box placement.

## Provenance

openfilm/openfilm plugins/film/skills/film/SKILL.md, plugins/cut/skills/cut/SKILL.md

## Links

- part of [OpenFilm](../repo/openfilm--openfilm.md) (`repo:openfilm/openfilm`): method:write-a-film-as-an-html-timeline-of-clip-tracks provenance names 'openfilm openfilm'
- uses [HTML](../format/html.md) (`format:html`): method:write-a-film-as-an-html-timeline-of-clip-tracks summary names 'html'

## Linked from

- [Same t, same picture engine suite](../verifier/same-t-same-picture-engine-suite.md) (`verifier:same-t-same-picture-engine-suite`) verifies this
