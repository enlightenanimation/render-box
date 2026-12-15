# Commercial pipeline

An advertising production: brief, creative and script, boards, client approval, pre-production, production (shoot or render), editorial, sound, grade, versions and cutdowns.

Ask for it by: TV spot, advert production, commercial with cutdowns, brand ad. Lead skill: `skills/render-box-product-ad/SKILL.md`. Run the stages in order; a stage starts only when the gate before it passed, and a failed gate sends the work back to the stage that made it (`docs/loop.md`).

Customers ask for it as: tv ad; tv spot; a commercial; an advert; advert for; brand ad; social ad; cutdowns; spot for; ad campaign; une pub; anuncio; werbespot; 广告片; 电视广告; cm映像; 광고 영상; рекламный ролик; tv commercial; ad film; product ad; brand spot; 30s spot; advert for our; advertisement for; ad spot; promo spot; 15-second; 30-second; 20-second spot; ends on the logo; logo at the end; pack shot at the end.

Words and deliverables that point to it: ad, ads, advert, advertisement, commercial, spot, brand, campaign, advertising, commercials, logo, promo, spots, sponsor.

When a brief could also be another kind, ask: Is it an advert that sells a product or brand, for a set air time?

Kind skill, every stage in full: `skills/render-pipeline-commercial/SKILL.md`.

Project types that follow it: `product-ad` (whole), `templated-batch-video` (stages versions).

Styles whose craft follows it: `high-key-studio-white`. A style's own changes to each stage are on its page under Production.

Hosted maker decision for `product-ad`: mixed. Best for scenes, light and motion around the product, sent with the product photos as references. Not for the label, logo or exact model, which a generator can redraw: measure the label against the reference; when it fails, use the code route (the 3D product from its model).

## Stages

| # | Stage | Purpose | Skill | Operations (open route) | Hosted option | Gate | Hand-off |
|---|---|---|---|---|---|---|---|
| 1 | Brief and creative (`brief`) | Fix the product facts, claims, audience, lengths and the idea. | `skills/render-studio-brief/SKILL.md` | none: decided by people and written as files | code route | client approves the treatment | treatment to script |
| 2 | Script and boards (`script`) | Write the script to the lengths and board every shot. | `skills/render-studio-storyboard/SKILL.md` | `board.from_previs`, `svg.render` | image from references | client and legal approve the board | board to pre-production |
| 3 | Pre-production meeting (`ppm`) | Lock cast, locations or sets, product hero shots, wardrobe and schedule with the client. | `skills/render-pipeline-commercial/stages/ppm.md` | none: decided by people and written as files | code route | client signs the pre-production book | plan to production |
| 4 | Production (shoot or render) (`production`) | Shoot or render every board shot and the product hero shots. | `skills/render-box-product-ad/SKILL.md` | `blender.render`, `material.synth`, `cad.build` | video from references; image from references | product renders match the product's true colour and shape | rushes to editorial |
| 5 | Edit and conform (`edit`) | Replace the animatic piece by piece with finished shots and lock the cut. | `skills/render-studio-edit/SKILL.md` | `media.concat`, `video.transition`, `measure.cuts` | code route | picture lock: measure.cuts matches the cut list and the runtime | locked cut and timings to sound |
| 6 | Voice, score, effects and mix (`sound`) | Record or make the voices, write the score to the cut, add effects and mix to a loudness target. | `skills/render-studio-mix/SKILL.md` | `audio.speak`, `score.from_cuts`, `sound.cues`, `mix.build`, `audio.loudness` | speech; music; sound effect | mix gate: integrated loudness and true peak at the target (audio.loudness), dialogue lines checked (audio.line_check) | mix stems to finishing |
| 7 | Grade, master and deliver (`grade-deliver`) | Grade every shot to one look and write the masters the delivery asks for. | `skills/render-studio-grade-deliver/SKILL.md` | `video.grade`, `video.grade_match`, `media.transcode`, `media.verify` | code route | delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file | delivered masters |
| 8 | Versions and cutdowns (`versions`) | Cut the 30, 15 and 6 second versions and every aspect ratio. | `skills/render-box-templated-batch-video/SKILL.md` | `video.reframe`, `media.transcode`, `measure.cuts` | code route | each version runs to its length; media.verify passes | versions to the client |
| 9 | Client approvals (`review`) | Hold the agency and client reviews at board, offline and online. | `skills/render-studio-review/SKILL.md` | `media.evidence` | code route | final client sign-off | approval to air |

## Each round: what it needs, what it adds, and the world at its end

1. **Brief and creative.** Needs from the stage before: the request. In: client brief, product facts. Out: creative treatment, brief.json. Owner: creative director, producer. Check that ends it: client approves the treatment. World at end: creative treatment, brief.json, added to the world.
2. **Script and boards.** Needs from the stage before: treatment to script. In: treatment. Out: script, storyboard. Owner: writer, board artist. Check that ends it: client and legal approve the board. World at end: script, storyboard, added to the world beside the outputs of stage 1.
3. **Pre-production meeting.** Needs from the stage before: board to pre-production. In: board. Out: pre-production book. Owner: producer. Check that ends it: client signs the pre-production book. World at end: pre-production book, added to the world beside the outputs of stages 1 to 2.
4. **Production (shoot or render).** Needs from the stage before: plan to production. In: plan, product assets. Out: rushes or renders. Owner: director, crew or CG team. Check that ends it: product renders match the product's true colour and shape. World at end: rushes or renders, added to the world beside the outputs of stages 1 to 3.
5. **Edit and conform.** Needs from the stage before: rushes to editorial. In: animatic, finished shots. Out: locked cut (EDL or timeline), picture-lock movie. Owner: editor. Check that ends it: picture lock: measure.cuts matches the cut list and the runtime. World at end: locked cut (EDL or timeline), picture-lock movie, added to the world beside the outputs of stages 1 to 4.
6. **Voice, score, effects and mix.** Needs from the stage before: locked cut and timings to sound. In: locked cut, script. Out: dialogue stems, score, effects, final mix. Owner: sound designer, composer, mixer. Check that ends it: mix gate: integrated loudness and true peak at the target (audio.loudness), dialogue lines checked (audio.line_check). World at end: dialogue stems, score, effects, final mix, added to the world beside the outputs of stages 1 to 5.
7. **Grade, master and deliver.** Needs from the stage before: mix stems to finishing. In: locked cut, final mix. Out: graded master, delivery files. Owner: colourist, finishing. Check that ends it: delivery gate: measure.grade within the look's ranges; media.verify passes every delivery file. World at end: graded master, delivery files, added to the world beside the outputs of stages 1 to 6.
8. **Versions and cutdowns.** Needs from the stage before: delivered masters. In: graded master. Out: cutdowns, aspect versions. Owner: editor. Check that ends it: each version runs to its length; media.verify passes. World at end: cutdowns, aspect versions, added to the world beside the outputs of stages 1 to 7.
9. **Client approvals.** Needs from the stage before: versions to the client. In: versions. Out: approvals. Owner: producer, agency. Check that ends it: final client sign-off. World at end: approvals, added to the world beside the outputs of stages 1 to 8.

## Studio practice, from published sources

- **Creative brief.** purpose: State objectives, audience, mandatories, budget, timings and the sign-off process.
- **Concept, script and storyboard.** purpose: Develop ideas, choose one, then write the script and boards. gate: Client signs off tone, claims, casting direction and the logic of the campaign.
- **Script clearance.** purpose: Check the script and the evidence for claims before shooting. gate: Clearcast approval of the script.
- **Pre-production.** purpose: Turn the idea into a shootable plan with casting, locations, schedule and shot list.
- **Shoot.** purpose: Capture usable performances, clean sound and enough coverage for the edit.
- **Edit, grade, sound and supers.** purpose: Cut to the needed formats, correct colour, mix and add text.
- **Rough-cut and final clearance.** purpose: Clearcast watches the cut for compliance and legal text legibility. gate: Final clearance of the clocked ad before air.
- **Delivery.** purpose: Deliver masters, versions and subtitles that the platform accepts. handoff: Digital delivery to the stations for the allotted airtime.

Sources:

- The ad clearance process (Clearcast, ): https://clearcast.co.uk/clearance-process/
- Make a TV ad (Thinkbox, 2025): https://thinkbox.tv/getting-on-tv/5-steps-to-getting-on-tv/4-make-a-tv-ad
- A guide to the TV commercial production process (Salocin Group (Edit), ): https://salocin-group.com/edit/insights/a-guide-to-the-tv-commercial-production-process/
- TV Commercial Production: The Guide (Studio Liddell, ): https://studioliddell.com/news/tv-commercial-production-the-guide
