# puppet.render

Render Box operation · `op:puppet.render`

A 2D cut-out puppet driven by the files the 3D figures use (worker/puppet.py's docstring).

- Source: ops.py (OPS['puppet.render'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: 2D puppetry, puppet animation, puppet.render, 木偶动画
- 'puppet animation' also names, in rank order: `style:2d-cut-out-and-rigged-puppet`

## Guidance

A 2D cut-out puppet driven by the files the 3D figures use (worker/puppet.py's docstring). rig is render.puppet_rig.v1: size, fps, background (#rrggbb or a picture), px_per_m, ground_y and parts [{id, image, pivot (in its picture), at (in its parent's picture, or the frame), parent?, z?, rot?, scale?, sprites? {name: picture}, joint?, toward?, aim?, contact?, limits?, bend? {to, from, until, cells?}}], with mouth {part, channel? (jawOpen), sprites [[sprite, from_value]]}, blink {part, sprite, channels?, above?} and follow (a motion joint the root part travels with). Every picture is one of the call's inputs. Drivers, each optional: curves (.curves.jsonl rows {part, ch: rot|x|y|scale|sprite, f, v}, linear between keys), motion (video.pose_track's, motion.match's or motion.retarget's motion.json, or a .bvh, seen from view front or side: a part with joint, toward and aim lies along that bone on screen) and face (a render.face_curves.v1 face.json from face.from_audio, so a voice moves the mouth, or from video.pose_track; face_start is the frame its first frame is on). bend is a mesh deform: the part's picture becomes a strip of cells quads (default 12) from from to until (points in its picture), each vertex skinned toward its child part to by its share of that way, so an elbow or a tail bends instead of hinging; a view swap is a sprite key. audio is muxed in; frames defaults to the longest driver. Writes out/<name>.mp4 (name default puppet; .webm without H.264), out/motion.json (render.motion.v1: every pivot and contact point in metres, the parts' screen angles with their limits, for measure.motion) and out/report.json (what drove each part, the mouth sprite each frame, the first, middle and last frames' pixel SHA-256: the same inputs draw the same pixels). Save out/ in a world after each rig or curve edit and run world_render_diff on the clip to measure what the edit changed on screen. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for 2D cut-out puppets driven by figure curves. Not for 3D figures: use blender.render.

## Choice

- Best for: 2D cut-out puppets driven by figure curves
- Not for: 3D figures
- Instead: `blender.render`
- Costs: cpu on cpu, start 45.0 s, 0.03 s per frame (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['puppet.render'] guidance
- Evidence (costs, estimate): design estimate: Pillow draws a dozen parts on a 1080p frame and FFmpeg encodes it
- Evidence (limits, row): ops.py OPS['puppet.render'] params and guidance
- Evidence (instead, row): ops.py OPS['blender.render'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [synctoon](../repo/automate-animation--synctoon.md) (`repo:automate-animation/synctoon`) alternative to this
- [Inochi2D](../repo/inochi2d--inochi2d.md) (`repo:inochi2d/inochi2d`) alternative to this
- [PSD2Live](../repo/tsunehimatoi--psd2live.md) (`repo:tsunehimatoi/psd2live`) alternative to this
- [render-box-2d-sprite-tileset-and-ui-kit](../skill/render-box-2d-sprite-tileset-and-ui-kit.md) (`skill:render-box-2d-sprite-tileset-and-ui-kit`) uses this
- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-character-showcase-and-turnaround](../skill/render-box-character-showcase-and-turnaround.md) (`skill:render-box-character-showcase-and-turnaround`) uses this
- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-rigged-character-and-motion-cycle](../skill/render-box-rigged-character-and-motion-cycle.md) (`skill:render-box-rigged-character-and-motion-cycle`) uses this
- [render-box-route-and-journey-map](../skill/render-box-route-and-journey-map.md) (`skill:render-box-route-and-journey-map`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [render-pipeline-cut-out-2d](../skill/render-pipeline-cut-out-2d.md) (`skill:render-pipeline-cut-out-2d`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Bone-rigged vector mascot](../style/2d-cut-out-and-rigged-puppet--bone-rigged-vector-mascot.md) (`style:2d-cut-out-and-rigged-puppet/bone-rigged-vector-mascot`) uses this
- [Game skeletal character](../style/2d-cut-out-and-rigged-puppet--game-skeletal-character.md) (`style:2d-cut-out-and-rigged-puppet/game-skeletal-character`) uses this
- [Paper cut-out](../style/2d-cut-out-and-rigged-puppet--paper-cut-out.md) (`style:2d-cut-out-and-rigged-puppet/paper-cut-out`) uses this
- [Performance-driven broadcast puppet](../style/2d-cut-out-and-rigged-puppet--performance-driven-broadcast-puppet.md) (`style:2d-cut-out-and-rigged-puppet/performance-driven-broadcast-puppet`) uses this
- [Rubber hose](../style/2d-cut-out-and-rigged-puppet--rubber-hose.md) (`style:2d-cut-out-and-rigged-puppet/rubber-hose`) uses this
- [Silhouette and shadow puppet](../style/2d-cut-out-and-rigged-puppet--silhouette-and-shadow-puppet.md) (`style:2d-cut-out-and-rigged-puppet/silhouette-and-shadow-puppet`) uses this
- [Swap-image avatar](../style/2d-cut-out-and-rigged-puppet--swap-image-avatar.md) (`style:2d-cut-out-and-rigged-puppet/swap-image-avatar`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`) uses this
- [Flat character animation](../style/flat-vector--flat-character-animation.md) (`style:flat-vector/flat-character-animation`) uses this
- [Mid-century modern](../style/mid-century-modern.md) (`style:mid-century-modern`) uses this
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`) uses this
- [Limited-animation cartoon](../style/mid-century-modern--limited-animation-cartoon.md) (`style:mid-century-modern/limited-animation-cartoon`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [W3C CSS Transforms Level 1](https://www.w3.org/TR/css-transforms-1/) · Reviewed 2026-12-12 · For puppet.render, independently map each local pivot to its attachment in the parent image. Include scale and rotation before composing with the parent transform.
  **Limit** · CSS supplies the matrix convention for comparison. Check the rig’s axes, rotation signs and sprite timing even when the hinge stays connected.
- [Pillow inverse affine image transform](https://pillow.readthedocs.io/en/stable/reference/ImageTransform.html) · Reviewed 2026-12-12 · puppet.render inverts each part transform to sample its sprite with bicubic interpolation, then alpha-composites in z order. The rig defines parent pivots, and curves can control rotation and sprite swaps.
  **Limit** · Projection of motion onto a 2D rig cannot recover occluded body geometry. Sprite coverage and pivot placement still require authoring.
