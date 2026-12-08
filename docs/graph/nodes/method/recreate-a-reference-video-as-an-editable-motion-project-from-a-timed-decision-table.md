# Recreate a reference video as an editable motion project from a timed decision table

Method · `method:recreate-a-reference-video-as-an-editable-motion-project-from-a-timed-decision-table`

Read a reference clip into a table of time ranges, each with the motion decision to keep and the content to swap in, then rebuild it as editable HTML motion, compare at a few key moments and fix in one batch.

- Source: https://github.com/nexu-io/openmotion/blob/7b923c4a8fd6176c15906c49ec31f05b5ea561ac/skills/openmotion-recreate/SKILL.md
- Also called: MOTION.md, make one like this, motion remake, recreate reference video, video to template

## When to use

Someone hands over a finished video or link and wants their own version, or a reusable template, with the same feel.

## Decide

Keep the reference's structure, timing and motion decisions; replace only content, brand and assets; footage, people and music become separate replaceable assets.

## Inputs

Reference video, the user's copy, brand marks and assets, target canvas size and frame rate.

## Method

Watch the reference and write a timed table: for each range the decision to keep (zoom into a number, ring opens, mark carries into end frame) and the content for this cut. Build the composition as editable HTML/CSS/JS on a seekable timeline with every text and brand element editable. Generate only the parts code cannot draw, as separate assets. Render, then compare side by side with the reference at up to four representative moments; fix clear defects in at most one batch; export and hand over the editable project. For a template, also ship assets, preview and an editing guide.

## Expected artifact

Editable motion project (HTML composition plus assets), a rendered MP4 and a side-by-side comparison; for templates a folder or ZIP package.

## Check

Side-by-side frames at the chosen moments match composition, motion and pacing; every swapped text renders; the project reopens editable.

## Failure clue

Copying upstream source wholesale, adding decorative effects the reference lacks, or treating an MP4 as the editable project.

## Provenance

nexu-io/openmotion skills/openmotion-recreate, skills/openmotion-video-to-template, examples/reference-reveal/MOTION.md

## Links

- alternative to [Author a motion graphic as scoped HTML plus a seeked GSAP timeline](author-a-motion-graphic-as-scoped-html-plus-a-seeked-gsap-timeline.md) (`method:author-a-motion-graphic-as-scoped-html-plus-a-seeked-gsap-timeline`): starts from a reference clip and a keep/replace table instead of a blank brief
- part of [OpenMotion](../repo/nexu-io--openmotion.md) (`repo:nexu-io/openmotion`)
- requires [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`)
- uses [web.capture](../op/web.capture.md) (`op:web.capture`)
