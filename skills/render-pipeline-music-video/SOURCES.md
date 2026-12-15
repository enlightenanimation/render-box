# Sources

Every sentence here was written for this skill; nothing is copied. The stage order and stage names follow the
studio pipeline table for music video in the pipeline layer (kind `music-video`). The method behind stages 1 to 4 is
the lead skill `render-box-music-video`, whose own sources list what was read for it. Operation names and parameters
come from this repository's own op table (Apache-2.0).

## Pages read (recorded as read in the grid lessons, 14 Dec 2026)

- https://www.videomaker.com/article/c3/17048-rocking-out-with-a-music-video/ : the music drives the edit; matching
  looks for repeated sections (stages 1 and 4).
- https://librosa.org/doc/0.10.2/generated/librosa.beat.beat_track.html : the beat grid cuts are placed on (stage 1).
- https://librosa.org/doc/0.10.2/auto_examples/plot_segmentation.html : verse and chorus sections from structure
  (stage 1).
- https://www.audiolabs-erlangen.de/resources/MIR/FMP/C6/C6.html : tempo and beat tracking, worked (stage 1).
- https://help.filmhub.com/en/articles/2663770-video-audio-requirements : delivery requirements that fail QC (stage 5).

## Practice from practitioners (Reddit, GitHub)

Read 14 Dec 2026: public agent-skill files on GitHub and Reddit threads; newest first in each stage, dates are the
source's own.

- treatment: https://github.com/Zst2001/music-video-skills (2026-11-13): measure beats, onsets and energy first; section guesses are only places to look.
  https://github.com/makevoid/motion-graphics-music-video-skill (2026-09-26): plan the whole song and its cost bounds before generating.
- storyboard: https://github.com/Dracowyn/ai-music-video-skill (2026-09-30): anchor every shot time to a beat or lyric word; shot length follows what the viewer must read.
- production: https://github.com/Dracowyn/ai-music-video-skill (2026-09-30): choose the lip-sync route first; measure stem offsets against the mix.
- edit: https://github.com/Zst2001/music-video-skills (2026-11-13): cutting every beat tires the viewer; a returning chorus brings back the motif changed.
  https://github.com/Dracowyn/ai-music-video-skill (2026-09-30): the song is the clock; never cut inside a sung word.
- grade-deliver: https://github.com/wahyuda110/lyric-video-skills (2026-12-02): short-form takes the strongest section, vertical.
  https://github.com/Dracowyn/ai-music-video-skill (2026-09-30): tag BT.709 and deliver with the master mix. https://github.com/saucetech/music-video-skill (2026-03-18): beat-aligned 15 to 30 s vertical clips. GitHub only: no Reddit source for this stage.
- review: https://github.com/Zst2001/music-video-skills (2026-11-13): hide the subtitles and check the action still reads. https://github.com/Dracowyn/ai-music-video-skill (2026-09-30): contact sheets at every cut.
  https://github.com/saucetech/music-video-skill (2026-03-18): face similarity on boards before generation and on clips after.

## Repositories that make this kind

- lead skill: https://github.com/CPJKU/beat_this : beat and downbeat tracking, read for `render-box-music-video`.
- storyboard: https://github.com/win-hao/music-mv : every frame drawn from t, staged on lyric timings and beats, one canvas per shot.
- production: https://github.com/rain-dust/paper-vinyl : accents are visible events timed from the track.
- grade-deliver: https://github.com/mexicat/pdoom-video : any song time renders the same frame; stills and contact sheets for review.
- treatment (whole film): https://github.com/n1m21n/infinite : plan a music film as a table of sections, bars, picture, motion and driver.


## Documents read (open licences, passages opened 14 Dec 2026)

- treatment and edit: https://github.com/iart-ai/motion-design-skills/blob/HEAD/skills/beat-sync-editing/SKILL.md (MIT):
  frames per beat = (60 / BPM) x fps, so cuts are frame-exact; shape establish, develop, climax, resolve.
- storyboard: https://github.com/Dracowyn/ai-music-video-skill/blob/HEAD/skills/ai-music-video/SKILL.md (MIT): the board
  covers 0 to the end with no gaps, a hook in the first 3 s, no cut inside a sung word; a person sees a contact sheet.
- review: https://github.com/voyager67/AI-Creative-Production-Toolkit/blob/HEAD/skills/audio-mastering-preflight/SKILL.md
  (Apache-2.0): voice cloning needs rights and consent; lyrics and captions are checked for names, numbers and timing.
- production and grade-deliver: no document from the pile is cited yet for these stages.
