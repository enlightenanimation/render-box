# Music video pipeline

A music video: track and treatment, boards, production (shoot or animation), beat-synced editorial, grade and delivery.

Ask for it by: music video production, animated music video, video for a song, promo for a single, record label promo, music promo. Lead skill: `skills/render-box-music-video/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: music video; video for my song; video for our single; promo for a single; cut to the beat; lyric video; lyrics on screen; visualizer; audio reactive; music reactive; videoclip; clip musical; musikvideo; 音乐视频; 音乐mv; ミュージックビデオ; 뮤직비디오; клип на песню; music clip; official video; song video; performance video; band video; album visuals; for my track; my new song; our new single; for the band; visual for my song; music visual; for the single.

Words and deliverables that point to it: song, track, single, album, band, rapper, beat, beats, lyrics, lyric, mv, rap, songs, tracks, musician, singer, dj, techno, punk, rock, jazz, edm, hiphop, electronic, synth.

When a brief could also be another kind, ask: Is it set to one song and cut to its music?

Kind skill, every stage in full: `skills/render-pipeline-music-video/SKILL.md`.

Project types that follow it: `audio-visualizer-and-lyric-video` (stages production, edit), `music-video` (whole).

Hosted maker decision for `music-video`: mixed. Best for performance and story shots cut to the song. Not for the beat grid, the cut points or lyrics on screen: use the code route (beat analysis, cut, type).

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | Track and treatment (`treatment`) | Read the track's structure and write the treatment. | `skills/render-pipeline-music-video/stages/treatment.md` | `music.sections`, `music.beats` | code route | artist approves the treatment | treatment to boards |
| 2 | Storyboard (`storyboard`) | Draw every shot's framing, action and timing. | `skills/render-studio-storyboard/SKILL.md` | `board.from_previs`, `svg.render`, `image.edit` | image from references (storyboard frame from character sheet) | board gate: one frame per shot, the slide question passes (render-studio-frames-are-film) | boards to editorial |
| 3 | Production (`production`) | Shoot or animate the sections. | `skills/render-box-music-video/SKILL.md` | `blender.render`, `puppet.render` | video from references; video from first and last frames | rushes review | footage to editorial |
| 4 | Beat-synced edit (`edit`) | Cut to the track's beats and sections. | `skills/render-studio-edit/SKILL.md` | `music.beats`, `measure.cuts`, `media.concat` | code route | cuts land on beats within one frame (measure.cuts) | cut to grade |
| 5 | Grade, master and deliver (`grade-deliver`) | Grade every shot to one look and write the masters the delivery asks for. | `skills/render-studio-grade-deliver/SKILL.md` | `video.grade`, `video.grade_match`, `media.transcode`, `media.verify` | code route | delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file | delivered masters |
| 6 | Review and dailies (`review`) | Show each stage's work to the director at a fixed rhythm and record notes and approvals against versions. | `skills/render-studio-review/SKILL.md` | `media.evidence`, `measure.visual` | code route | each version is approved, or noted and sent back, before it feeds the next stage | approved versions to the next stage |

## Each round: what it needs, what it adds, and the world at its end

1. **Track and treatment.** Needs from the stage before: the request. In: track, artist brief. Out: treatment, section map. Owner: director. Check that ends it: artist approves the treatment. World at end: treatment, section map, added to the world.
2. **Storyboard.** Needs from the stage before: treatment to boards. In: script, designs. Out: board frames per shot. Owner: story artist. Check that ends it: board gate: one frame per shot, the slide question passes (render-studio-frames-are-film). World at end: board frames per shot, added to the world beside the outputs of stage 1.
3. **Production.** Needs from the stage before: boards to editorial. In: boards, track. Out: footage or animated scenes. Owner: director, crew or animators. Check that ends it: rushes review. World at end: footage or animated scenes, added to the world beside the outputs of stages 1 to 2.
4. **Beat-synced edit.** Needs from the stage before: footage to editorial. In: footage, beat map. Out: locked cut. Owner: editor. Check that ends it: cuts land on beats within one frame (measure.cuts). World at end: locked cut, added to the world beside the outputs of stages 1 to 3.
5. **Grade, master and deliver.** Needs from the stage before: cut to grade. In: locked cut, final mix. Out: graded master, delivery files. Owner: colourist, finishing. Check that ends it: delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file. World at end: graded master, delivery files, added to the world beside the outputs of stages 1 to 4.
6. **Review and dailies.** Needs from the stage before: delivered masters. In: versioned renders from every stage. Out: notes per shot and version, approvals. Owner: director, supervisors, production coordinator. Check that ends it: each version is approved, or noted and sent back, before it feeds the next stage. World at end: notes per shot and version, approvals, added to the world beside the outputs of stages 1 to 5.

## Studio practice, from published sources

- **Label brief and budget.** purpose: Learn the budget and the creative direction the label or artist wants.
- **Treatment.** purpose: Put the concept, key scenes, style and tone on paper within the budget. gate: The artist approves the treatment; keep the approval in writing.
- **Storyboard, shot list, schedule.** purpose: Plan shots, crew, cast and time slots around the approved treatment. handoff: The schedule goes to crew and talent.
- **Playback preparation.** purpose: Prepare the song in segments with audio countdowns so takes can be synced.
- **Shoot.** purpose: Capture performance to playback plus story and insert shots.
- **Edit.** purpose: Lay the performance first, then add story and b-roll, cutting to the music.
- **Effects, colour and label review.** purpose: Add effects and colour, and run cuts past the label. gate: The label sees cuts before the video is done.

Sources:

- How to make a music video (Wrapbook, 2021): https://www.wrapbook.com/blog/making-a-music-video
- How to film and edit a music video (StudioBinder, ): https://www.studiobinder.com/blog/how-to-film-and-edit-a-music-video/
- The Art of Making a Music Video (Videomaker, ): https://www.videomaker.com/article/13049
