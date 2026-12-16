# Anime studio production pipeline

Japanese studio practice: script, storyboard (e-konte), layout, key animation (genga) with second key, in-betweens (douga), colour design and finishing (shiage), backgrounds, photography and compositing (satsuei), editing and dubbing.

Ask for it by: anime production, Japanese animation studio, genga douga, e-konte storyboard, anime opening sequence. Lead skill: `skills/render-box-short-film/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: anime opening; anime style; anime look; japanese animation; japanese tv animation; anime intro; anime music video; anime short; anime trailer; op sequence; light novel trailer; アニメ; アニメ風; アニメーション; 动漫; 日式动画; 二次元动画; 애니메이션 오프닝; аниме; japanese cartoon; japanimation; tv anime; anime series; manga adaptation; light novel; magical girl; 日本动画; 日漫; 番剧; japanese tv show; japanese tv cartoon; japanese anime; anime-style; opening credits anime; ending sequence; japanese-animation.

Words and deliverables that point to it: anime, manga, cel, shonen, otaku, sakuga, chibi, mecha, isekai, shojo, shoujo, seinen, kawaii, japanese, weeaboo, ova.

When a brief could also be another kind, ask: Should it look like Japanese TV or film animation, with drawn keys and in-betweens?

Kind skill, every stage in full: `skills/render-pipeline-anime-studio/SKILL.md`.

Styles whose craft follows it: `anime`. A style's own changes to each stage are on its page under Production.

Hosted maker decision for `short-film`: mixed. Best for characters, performances, plates and shots: generate each shot from the character sheet and its storyboard frame. Not for titles, credits, the cut, the mix or a shot that must hold exact blocking: use the code route (edit, type, Blender previs).

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | Brief and premise (`brief`) | Fix what is being made, for whom, at what length and with what constraints, and the idea in one line. | `skills/render-studio-brief/SKILL.md` | none: decided by people and written as files | code route | brief lock: every constraint named and measurable | brief to writing |
| 2 | Script and story (`script`) | Write the script or treatment to time. | `skills/render-studio-script/SKILL.md` | `story.compile`, `audio.speak`, `media.probe` | code route | script lock: a scratch read (audio.speak) timed by media.probe fits the runtime; story.compile reports no continuity break | script to boards |
| 3 | Character and colour design (`design`) | Set model sheets and the colour script that every cut follows. | `skills/render-studio-look-dev/SKILL.md` | `image.edit`, `image.palette_lock` | character sheet image | design lock by the director | sheets to layout and finishing |
| 4 | Storyboard (e-konte) (`e-konte`) | Draw the cut-numbered storyboard with action, dialogue and seconds per cut. | `skills/render-studio-storyboard/SKILL.md` | `board.from_previs`, `image.edit` | image from references (storyboard frame) | board lock: every cut numbered and timed | cuts to layout |
| 5 | Layout (`layout`) | Draw each cut's layout: frame, characters, background guide and camera work. | `skills/render-studio-layout/SKILL.md` | `image.perspective` | code route | layout check by the animation director | background guide to art; layout to key animation |
| 6 | Key animation (genga, second key) (`genga`) | Draw key frames on the layout, then a second-key pass to settle line and model. | `skills/render-pipeline-anime-studio/stages/genga.md` | `svg.strokes`, `image.anime_fx` | code route | animation director check on model and acting | keys to in-betweens |
| 7 | In-betweens (douga) (`douga`) | Draw the in-betweens and clean line for every frame. | `skills/render-pipeline-anime-studio/stages/douga.md` | `svg.strokes` | code route | in-between check: frame count matches the timing sheet | frames to finishing |
| 8 | Art and backgrounds (`backgrounds`) | Paint the backgrounds from the background guides. | `skills/render-studio-layout/SKILL.md` | `image.paint`, `image.watercolour` | image from references (background) | art director approves the art board, then each background | backgrounds to photography |
| 9 | Colour and finishing (shiage) (`shiage`) | Paint frames to the colour design. | `skills/render-pipeline-anime-studio/stages/shiage.md` | `image.palette_lock`, `image.shadow_threshold` | code route | colour check against the colour design | painted frames to photography |
| 10 | Photography and compositing (satsuei) (`satsuei`) | Composite frames over backgrounds with camera work, glow, blur and light effects. | `skills/render-pipeline-anime-studio/stages/satsuei.md` | `ffmpeg.run`, `image.anime_fx`, `video.steady_style` | code route | cut checked in rushes | cuts to editing |
| 11 | Edit and conform (`edit`) | Replace the animatic piece by piece with finished shots and lock the cut. | `skills/render-studio-edit/SKILL.md` | `media.concat`, `video.transition`, `measure.cuts` | code route | picture lock: measure.cuts matches the cut list and the runtime | locked cut and timings to sound |
| 12 | Voice, score, effects and mix (`sound`) | Record or make the voices, write the score to the cut, add effects and mix to a loudness target. | `skills/render-studio-mix/SKILL.md` | `audio.speak`, `score.from_cuts`, `sound.cues`, `mix.build`, `audio.loudness` | speech; music; sound effect | mix gate: integrated loudness and true peak at the target (audio.loudness), dialogue lines checked (audio.line_check) | mix stems to finishing |
| 13 | Grade, master and deliver (`grade-deliver`) | Grade every shot to one look and write the masters the delivery asks for. | `skills/render-studio-grade-deliver/SKILL.md` | `video.grade`, `video.grade_match`, `media.transcode`, `media.verify` | code route | delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file | delivered masters |
| 14 | Review and dailies (`review`) | Show each stage's work to the director at a fixed rhythm and record notes and approvals against versions. | `skills/render-studio-review/SKILL.md` | `media.evidence`, `measure.visual` | code route | each version is approved, or noted and sent back, before it feeds the next stage | approved versions to the next stage |

## Each round: what it needs, what it adds, and the world at its end

1. **Brief and premise.** Needs from the stage before: the request. In: request, references. Out: brief.json, premise. Owner: producer, director. Check that ends it: brief lock: every constraint named and measurable. World at end: brief.json, premise, added to the world.
2. **Script and story.** Needs from the stage before: brief to writing. In: brief, premise. Out: script with timings. Owner: writer. Check that ends it: script lock: a scratch read (audio.speak) timed by media.probe fits the runtime; story.compile reports no continuity break. World at end: script with timings, added to the world beside the outputs of stage 1.
3. **Character and colour design.** Needs from the stage before: script to boards. In: script. Out: model sheets, colour designs. Owner: character designer, colour designer. Check that ends it: design lock by the director. World at end: model sheets, colour designs, added to the world beside the outputs of stages 1 to 2.
4. **Storyboard (e-konte).** Needs from the stage before: sheets to layout and finishing. In: script, designs. Out: e-konte with cut numbers and timings. Owner: director, storyboard artist. Check that ends it: board lock: every cut numbered and timed. World at end: e-konte with cut numbers and timings, added to the world beside the outputs of stages 1 to 3.
5. **Layout.** Needs from the stage before: cuts to layout. In: e-konte. Out: layout sheets per cut. Owner: key animator. Check that ends it: layout check by the animation director. World at end: layout sheets per cut, added to the world beside the outputs of stages 1 to 4.
6. **Key animation (genga, second key).** Needs from the stage before: background guide to art; layout to key animation. In: approved layouts, timing sheet. Out: key frames, timing sheet. Owner: key animator, second-key animator. Check that ends it: animation director check on model and acting. World at end: key frames, timing sheet, added to the world beside the outputs of stages 1 to 5.
7. **In-betweens (douga).** Needs from the stage before: keys to in-betweens. In: keys, timing sheet. Out: clean frames. Owner: in-betweener. Check that ends it: in-between check: frame count matches the timing sheet. World at end: clean frames, added to the world beside the outputs of stages 1 to 6.
8. **Art and backgrounds.** Needs from the stage before: frames to finishing. In: layouts, art board. Out: background paintings. Owner: art director, background artists. Check that ends it: art director approves the art board, then each background. World at end: background paintings, added to the world beside the outputs of stages 1 to 7.
9. **Colour and finishing (shiage).** Needs from the stage before: backgrounds to photography. In: clean frames, colour designs. Out: painted frames. Owner: finishing artists. Check that ends it: colour check against the colour design. World at end: painted frames, added to the world beside the outputs of stages 1 to 8.
10. **Photography and compositing (satsuei).** Needs from the stage before: painted frames to photography. In: painted frames, backgrounds, timing sheet. Out: composited cuts. Owner: photography director, compositors. Check that ends it: cut checked in rushes. World at end: composited cuts, added to the world beside the outputs of stages 1 to 9.
11. **Edit and conform.** Needs from the stage before: cuts to editing. In: animatic, finished shots. Out: locked cut (EDL or timeline), picture-lock movie. Owner: editor. Check that ends it: picture lock: measure.cuts matches the cut list and the runtime. World at end: locked cut (EDL or timeline), picture-lock movie, added to the world beside the outputs of stages 1 to 10.
12. **Voice, score, effects and mix.** Needs from the stage before: locked cut and timings to sound. In: locked cut, script. Out: dialogue stems, score, effects, final mix. Owner: sound designer, composer, mixer. Check that ends it: mix gate: integrated loudness and true peak at the target (audio.loudness), dialogue lines checked (audio.line_check). World at end: dialogue stems, score, effects, final mix, added to the world beside the outputs of stages 1 to 11.
13. **Grade, master and deliver.** Needs from the stage before: mix stems to finishing. In: locked cut, final mix. Out: graded master, delivery files. Owner: colourist, finishing. Check that ends it: delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file. World at end: graded master, delivery files, added to the world beside the outputs of stages 1 to 12.
14. **Review and dailies.** Needs from the stage before: delivered masters. In: versioned renders from every stage. Out: notes per shot and version, approvals. Owner: director, supervisors, production coordinator. Check that ends it: each version is approved, or noted and sent back, before it feeds the next stage. World at end: notes per shot and version, approvals, added to the world beside the outputs of stages 1 to 13.

## Studio practice, from published sources

- **Series composition and script.** purpose: Decide which storylines each episode shows and write them. handoff: Scripts and settings go on to storyboard.
- **Designs and colour designation.** purpose: Fix the character designs, settings and the colours each character uses.
- **Storyboard (e-konte).** purpose: The blueprint: what each cut shows, from what camera angle, with written instructions.
- **Layout.** purpose: Design how characters and backgrounds are arranged and move, from the storyboard. gate: The director must approve the layout before work goes further.
- **Key animation and timesheet.** purpose: Draw the pivotal poses of each movement and record timing.
- **Animation director corrections.** purpose: Keep drawing quality and character consistency across the episode.
- **In-betweens.** purpose: Draw the frames between keys to make continuous movement.
- **Background art.** purpose: Paint the backgrounds behind the characters.
- **Colouring (finishing).** purpose: Colour every drawing with the designated colours.
- **Compositing (satsuei), CG and special effects.** purpose: Combine coloured drawings and background art into footage following the timesheet.
- **Edit, voice, sound and final video check.** purpose: Cut the finished shots to length, record voices to picture, add music and effects and check the whole. gate: V-editing is the last check for problems in the footage.

Sources:

- Animation Production (Toei Animation, None): https://corp.toei-anim.co.jp/en/company/animation_production/animation_production-2.html
- How an anime is made (two-part explainer) (ABEMA Times, kato, 2026): https://times.abema.tv/en/articles/-/10229971?page=1
- Your Ultimate Guide to Anime Ending Credits, Part I (Anime News Network, 2016): https://www.animenewsnetwork.com/feature/2016-03-16/your-ultimate-guide-to-anime-ending-credits-part-i/.99852
