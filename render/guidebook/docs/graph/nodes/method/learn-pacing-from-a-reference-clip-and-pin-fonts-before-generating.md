# Learn pacing from a reference clip and pin fonts before generating

Method · `method:learn-pacing-from-a-reference-clip-and-pin-fonts-before-generating`

For agent-made HTML videos, give a sub-minute reference clip to copy rhythm and shot language, and fix fonts before generation because defaults fail.

- Source: no primary locator meeting the rule for this node type has been verified
- First published: unknown (no locator is recorded for it)
- Also called: pin fonts first, reference clip pacing

## When to use

Making a short code-rendered video whose pacing should match a style the author admires.

## Decide

Use a short reference clip as the timing source; declare font families and files up front rather than letting the agent pick.

## Inputs

Reference clip under one minute; chosen font files; script; sound library or TTS.

## Method

Have the agent extract cut times, beat spacing and camera moves from the reference; write those as a timing table; pin fonts in the page; generate; add library sound, falling back to TTS.

## Expected artifact

An MP4 whose cut rhythm tracks the reference and whose typography is the declared fonts.

## Check

Compare cut times of output and reference (scene detection) and confirm rendered glyphs come from the pinned fonts.

## Failure clue

Fallback or default fonts in the render; cut rhythm drifting from the reference table.

## Provenance

saved reference; saved reference

## Links

- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): read in austinz21/cinematic-skills at 0e5b3fe57574: skills/still-to-film/SKILL.md names 'hyperframes'
