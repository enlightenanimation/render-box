# Real-time and game cinematics pipeline

Cinematics made in or for a game engine: the shot plan, previs, voice, performance capture, lighting masters, the engine sequence, render or capture, edit and mix, grade and delivery.

Ask for it by: in-engine cutscene, game cinematic trailer, real-time cinematic, machinima. Lead skill: `skills/render-box-game-trailer-and-store-capsule/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: game cutscene; cutscene; in-engine cinematic; game engine; intro cinematic; game trailer; unreal cinematic; unity timeline; machinima; 游戏过场动画; 过场动画; 实时引擎; ゲームのカットシーン; 게임 시네마틱; катсцена; in-game cinematic; real time cinematic; realtime cinematic; engine rendered; story scene in the game; between levels; between missions; between chapters; story scene; in-game scene; rendered by the game; played in the game; in-engine; game's engine; realtime engine.

Words and deliverables that point to it: cutscene, cutscenes, cinematic, engine, realtime, rpg, gameplay, unreal, unity, godot, sequencer, ingame, levels, missions, chapters, in-engine, playable.

When a brief could also be another kind, ask: Should it be rendered in the game's engine, inside the game?

Kind skill, every stage in full: `skills/render-pipeline-game-cinematics/SKILL.md`.

Project types that follow it: `game-trailer-and-store-capsule` (whole), `game-vfx-and-particle-effect` (stages sequence).

Styles whose craft follows it: `low-poly-voxel-and-ps1-retro`. A style's own changes to each stage are on its page under Production.

Hosted maker decision for `game-trailer-and-store-capsule`: code first. Best for the code route: a trailer shows real captured gameplay. Not for a generator, which would misrepresent the game: generated key art is a separate key-art project.

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | Shot plan (`plan`) | Decide every shot before building: route (in-engine or pre-rendered), frames, what it shows and its triggers. | `skills/render-pipeline-game-cinematics/stages/plan.md` | `story.compile`, `interactive.play` | code route | every shot has a route, a range and an owner | plan to previs |
| 2 | Previs (`previs`) | Block cameras and timing and lock the timing. | `skills/render-studio-previs/SKILL.md` | `previs.render`, `blender.preview` | code route | framing and timing approved; timing locked | timing to voice and performance |
| 3 | Voice (`voice`) | Record or synthesise the lines and pick takes that fit the locked timing. | `skills/render-studio-voice/SKILL.md` | `audio.speak` | speech | line lengths fit the locked timing | takes to performance |
| 4 | Performance capture and animation (`performance`) | Give every character its body motion and face for each shot, within the frames previs locked. | `skills/render-pipeline-game-cinematics/stages/performance.md` | `video.mocap`, `motion.retarget`, `motion.match`, `face.from_audio`, `measure.motion` | video from references (motion reference) | foot skate, jerk and lip timing measured (measure.motion) | clips to the sequence |
| 5 | Lighting masters (`light-masters`) | Light each location once, approve it on its key shots, and light every shot from its master. | `skills/render-pipeline-game-cinematics/stages/light-masters.md` | `blender.preview`, `measure.grade`, `web.capture` | code route | each master approved on its key shots | masters to the sequence |
| 6 | Engine sequence (`sequence`) | Put cameras, cuts, characters, performances, lights and effects on one sequence that plays through. | `skills/render-pipeline-game-cinematics/stages/sequence.md` | `web.capture`, `interactive.play`, `measure.cuts` | code route | plays through; cuts on the planned frames; blends in and out | sequence to render |
| 7 | Render or capture (`render`) | Turn each shot into frames: pre-rendered at film quality, or captured from a live playthrough. | `skills/render-pipeline-game-cinematics/stages/render.md` | `web.capture`, `blender.render`, `media.transcode`, `measure.visual` | code route | no first-frame pop, no cut flash, frame budget held | frames to edit |
| 8 | Edit (`edit`) | Cut the shots to the plan and lock picture. | `skills/render-studio-edit/SKILL.md` | `media.concat`, `measure.cuts` | code route | picture lock: measure.cuts matches the plan | cut to mix |
| 9 | Mix (`mix`) | Mix voice, music and effects to the target. | `skills/render-studio-mix/SKILL.md` | `mix.build`, `audio.loudness` | music; sound effect | loudness and true peak at the target (audio.loudness) | mix to delivery |
| 10 | Grade and deliver (`grade-deliver`) | Grade and deliver the movie or the in-engine build's capture. | `skills/render-studio-grade-deliver/SKILL.md` | `video.grade`, `media.transcode`, `media.verify` | code route | every check rerun on the delivered bytes (media.verify) | delivered cinematic |

## Each round: what it needs, what it adds, and the world at its end

1. **Shot plan.** Needs from the stage before: the request. In: brief, script. Out: cut plan: shots, route, frame ranges, triggers. Owner: cinematic director. Check that ends it: every shot has a route, a range and an owner. World at end: cut plan: shots, route, frame ranges, triggers, added to the world.
2. **Previs.** Needs from the stage before: plan to previs. In: cut plan. Out: blocking cameras and timing. Owner: previs artist. Check that ends it: framing and timing approved; timing locked. World at end: blocking cameras and timing, added to the world beside the outputs of stage 1.
3. **Voice.** Needs from the stage before: timing to voice and performance. In: script, locked timing. Out: picked takes. Owner: voice director. Check that ends it: line lengths fit the locked timing. World at end: picked takes, added to the world beside the outputs of stages 1 to 2.
4. **Performance capture and animation.** Needs from the stage before: takes to performance. In: previs, takes, rigs. Out: body motion, face curves, retargeted clips. Owner: mocap team, animators. Check that ends it: foot skate, jerk and lip timing measured (measure.motion). World at end: body motion, face curves, retargeted clips, added to the world beside the outputs of stages 1 to 3.
5. **Lighting masters.** Needs from the stage before: clips to the sequence. In: locations, key shots. Out: a lighting master per location and time of day. Owner: lighter. Check that ends it: each master approved on its key shots. World at end: a lighting master per location and time of day, added to the world beside the outputs of stages 1 to 4.
6. **Engine sequence.** Needs from the stage before: masters to the sequence. In: clips, masters, plan. Out: engine sequence, gameplay hand-off. Owner: cinematic designer. Check that ends it: plays through; cuts on the planned frames; blends in and out. World at end: engine sequence, gameplay hand-off, added to the world beside the outputs of stages 1 to 5.
7. **Render or capture.** Needs from the stage before: sequence to render. In: sequence. Out: frames or a captured playthrough. Owner: lighter, technical artist. Check that ends it: no first-frame pop, no cut flash, frame budget held. World at end: frames or a captured playthrough, added to the world beside the outputs of stages 1 to 6.
8. **Edit.** Needs from the stage before: frames to edit. In: frames. Out: locked cut. Owner: editor. Check that ends it: picture lock: measure.cuts matches the plan. World at end: locked cut, added to the world beside the outputs of stages 1 to 7.
9. **Mix.** Needs from the stage before: cut to mix. In: locked cut, takes. Out: mix. Owner: sound designer, mixer. Check that ends it: loudness and true peak at the target (audio.loudness). World at end: mix, added to the world beside the outputs of stages 1 to 8.
10. **Grade and deliver.** Needs from the stage before: mix to delivery. In: cut, mix. Out: delivered movie. Owner: finishing. Check that ends it: every check rerun on the delivered bytes (media.verify). World at end: delivered movie, added to the world beside the outputs of stages 1 to 9.

## Studio practice, from published sources

- **Script and narrative.** purpose: Draft a strong narrative early and lock the script late, so it can follow design changes.
- **Storyboards and animatic.** purpose: Set character, mood and framing for the story told across the game. gate: The game team gives final approval.
- **Layout and cameras.** purpose: Set lens, angle, depth of field, staging and cut timing.
- **Assets and rigs.** purpose: Build models and rigs within engine budgets, reusing pre-rendered characters at lower polygon counts.
- **Performance capture.** purpose: Record performances to make layout and, later, keyframe reference.
- **Sequences, shots and takes.** purpose: Edit the cinematic as shots inside sequences that people can work on separately.
- **Animation.** purpose: Animate the shots over the same environment geometry, returning them to the engine. handoff: Shots go back into the engine to be finished in context.
- **Lighting and effects.** purpose: Create the look and point attention with key, rim and fog lighting.
- **Render and composite.** purpose: Render frames offline where the film is linear, then composite.
- **Localisation.** purpose: Prepare lip-sync and artwork for each language.

Sources:

- The Animation Field Guide (Epic Games (Unreal Engine), ): https://cdn2.unrealengine.com/animation-field-guide-v1-2-10-b6bd31d52155.pdf
- Unreal Engine documentation: Sequencer and Movie Render Pipeline (Epic Games, ): https://dev.epicgames.com/documentation/unreal-engine/sequences-shots-and-takes-in-unreal-engine
- Gimme Somethin' to Shoot: filming the cinematics of StarCraft II (Blizzard Entertainment (SIGGRAPH Asia course), 2010): https://history.siggraph.org/wp-content/uploads/2025/07/2010-SA_Courses_Blizzard_Gimme-Somethin-to-Shoot.pdf
- How developers create cinematics (PC Gamer (developer interviews), 2019): https://www.pcgamer.com/how-developers-create-cinematics
