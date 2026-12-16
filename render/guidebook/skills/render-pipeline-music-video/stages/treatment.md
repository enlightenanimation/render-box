# Stage 1: track and treatment (`treatment`)

The music video kind owns this stage: the song is measured and the idea is written down for the artist to approve.
The measuring method (beat grid, downbeat phase, sections) is steps 1 and 2 of `render-box-music-video`; this page is
what the treatment must hold and how the stage ends.

## What it takes

The final master (never a draft mix), the right to use it, the artist's brief and references, the lyrics when words
will be seen or sung on screen, footage or a face when a performer appears.

## What to make

1. **The maps.** `music.beats` writes the beat grid and a click track; `music.sections` with that `out/beats.json`
   writes the sections on bar lines. Draw the section strip under the waveform and correct it by reading it.
2. **The treatment,** one page in the world:
   - the sub-kind: performance, concept, narrative, animated, score-first or fast vertical edit;
   - the idea in two sentences, and where the story turns (the bridge usually takes the turn);
   - one row per section: its look or location, its cutting interval in beats, what is on screen;
   - the style (`docs/styles/<style-slug>.md`) and its stepping (on twos, cuts land on even frames);
   - what the artist supplies and what is made here;
   - the deliverables: master size and rate, the vertical cut-down, any clean version.
3. **The lyric timing,** when sung lines are seen: `audio.separate` (vocals) then `audio.align` with the lyric text.

## The check

- Bar 1 of the click track agrees with the song by ear; if two downbeat phases tie, the song has a pickup: branch
  and try each.
- Every section boundary sits on a downbeat.
- The artist approves the treatment; the approved page is the version the storyboard reads.

## Usual failures

- Cut times taken from a draft mix, all wrong once the master arrives.
- A beat grid locked at double or half time and never checked against the click.
- A treatment that changes the look on every beat, so the song's structure is lost.
