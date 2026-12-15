# Sources

Every sentence in this skill was written for it; nothing is copied. Operation names and parameters come from this
repository's own operation table (Apache-2.0). A source is listed only when its page was fetched and the passage
read; dates and audience are given where the page shows them.

## Practice (repositories), read 14 Dec 2026

- https://github.com/kleer001/shot-gopher (MIT, 2 stars, no date shown): ingest order frames, depth, roto, matte,
  clean plate, solve, reconstruction; the solver needs camera travel; numbering starts at 0001; long shots can exhaust
  12 GB cards. Used in `breakdown`, `matchmove`, `prep`.
- https://github.com/rik-python/CC-VFX-Pipeline-AI-Centric (no licence shown, cited only, 1 star): shot order plate,
  prep, roto-paint, comp, review, delivery; `{show}_{part}_{seq}_{shot}_{task}` names with the script version setting
  the render version; ACEScg EXR at 4K with the ACES config set on launch; the wrong-config LUT error. Used in
  `breakdown`, `turnover`, `prep`.
- Open review players (searched, not read in full): https://github.com/D-Mad/FrameDeck (Apache-2.0),
  https://github.com/NicholaiVogel/plate. Only their stated features (A/B compare, OCIO playback) are used, in
  `review`.
- Read for `render-box-vfx-shot-on-footage` and relied on through it: https://studio.blender.org/training/track-match-2/
  (testing a solve at several depths), the compositing threads and videos listed in that skill's SOURCES.

## Studio material (read by the pipeline-sources thread, 14 Dec 2026)

- Netflix Partner Help Center: VFX best practices https://studiopartner.netflix.net/studio/branded-vfx-best-practices ;
  review delivery https://studiopartner.netflix.net/studio/branded-vfx-media-review-delivery-specifications ;
  slates https://studiopartner.netflix.net/studio/branded-vfx-slates-and-overlays-guidelines ; shot and version
  naming https://studiopartner.netflix.net/studio/branded-vfx-shot-version-naming-recommendations
- City of Toronto film office, Visual Effects Roles:
  https://www.toronto.ca/business-economy/industry-sector-support/film/careers-in-the-toronto-film-industry/visual-effects-roles/
- Foundry Nuke documentation, RotoPaint https://learn.foundry.com/nuke/content/reference_guide/draw_nodes/rotopaint.html
  and Inpaint https://learn.foundry.com/nuke/content/comp_environment/filters/simple_removal.html

## Gaps (marked, not invented)

- No practitioner source read for chart capture (`capture`), VFX layout as its own stage, plate handle lengths or a
  vendor's internal dailies.

## Practice from practitioners (GitHub skill files and Reddit threads, read 14 Dec 2026)

Dates are the source's own; each line restates the practice, never a copied passage.

- Script breakdown, bid and shot naming: A lead watches each shot, names the hard part and bids it; every file follows one show_seq_shot_task_vendor_version.frame pattern that code can validate. Read: https://github.com/vctrprzvfx/ComfyUI-VFX-Naming (2026-08-23); https://github.com/jdmacleod/netflix-vfx-naming (2025-01-03); https://www.reddit.com/r/vfx/comments/1vj9i0c/i_built_a_plate_trackability_checker_for/ (2026-08-08)
- Plate turnover and ingest: Pull native frames as sequences with handles, numbered from 1001, named by shot id, with camera reports and a reference movie. Whether the show look is baked in is written down per show (two sources disagree). Read: https://www.reddit.com/r/vfx/comments/1dpxhv1/tips_for_clientside_vfx_producers_to_optimize/ (2024-06-27); https://github.com/Wavefront-Labs/skills-library/blob/HEAD/skills/creative-arts/film-live-action/davinci-resolve/vfx-pulls-and-timeline-export.md (2026-11-17); https://github.com/pnardese/web-vfx-turnover (2026-01-13)
- Matchmove: Collect lens, sensor and grid data; undistort with overscan; solve with movers masked; render at overscan; redistort back. Read: https://github.com/75mm-studio/Lens-Distortion-Workflow/blob/HEAD/docs/3DE_to_Nuke_short.md (2019-04-04); https://github.com/mushyfruit/anycalib-nuke (2026-10-20); https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/post-production/vfx-compositing/SKILL.md (2026-07-11)
- Roto and prep: Repair bad frames first; machine matte per object; a person fixes coverage and edges, hair separately; write float EXR mattes. Read: https://github.com/fishfinger44/MatteDesk (2026-10-16); https://github.com/shauryadata/cleanplate (2026-08-21); https://github.com/lettidude/LiveActionAOV (2026-04-18)
- Layout: Recover horizon, vanishing points, camera height and scale from the plate (or a scan) before placing anything. Read: https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/post-production/vfx-compositing/SKILL.md (2026-07-11); https://github.com/mikejamesvfx/atlas-camera/blob/HEAD/docs/TECH_AND_DIFFERENTIATION.md (2026-07-02); https://x.com/vtuberkaibou/status/2130150713112346729 (2026-12-08)
- Animation and effects: Only one practice line found: write down what the element must obey (camera, light, scale, artefacts) before making it. Read: https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/post-production/vfx-compositing/SKILL.md (2026-07-11)
- Lighting and render: Light from on-set balls, chart and HDRI; if missing, estimate passes from the plate; hosted relighting is a new first pass to be checked, not trusted. Read: https://github.com/Wavefront-Labs/skills-library/blob/HEAD/skills/creative-arts/film-live-action/cinematography/green-screen-and-vfx-plate-photography.md (2026-11-17); https://github.com/lettidude/LiveActionAOV (2026-04-18); https://x.com/fal/status/2128274897793069136 (2026-12-02)
- Compositing: Work in one linear space; unpremultiply for colour; match levels, then lens (defocus, distortion, motion blur), grain last; judge in the sequence. Read: https://github.com/barrozo3d/nuke-em-all/blob/HEAD/references/nuke-compositing-nodes.md (2026-08-09); https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/post-production/vfx-compositing/SKILL.md (2026-07-11); https://www.reddit.com/r/vfx/comments/1w2eert/ai_video_lowers_the_cost_of_a_shot_it_doesnt/ (2026-08-30)
- Dailies and client review: Versioned movies with slate and burn-ins through the same colour transform every time; notes drawn on frames; wipe and difference against plate. Read: https://github.com/maruthuvfx/OpenReview (2026-10-14); https://github.com/Rapheus/daily (2026-06-03); https://github.com/AcademySoftwareFoundation/EncodingGuidelines (2023-02-15)
- Delivery: Deliver in the agreed format and container with a QC report; conform at the end. Read: https://www.reddit.com/r/vfx/comments/1dpxhv1/tips_for_clientside_vfx_producers_to_optimize/ (2024-06-27); https://github.com/libbyhu/vfx-shot-manager (2026-11-06); https://github.com/Wavefront-Labs/skills-library/blob/HEAD/skills/creative-arts/film-live-action/color-grading/qc-automated-tools-reports-and-dcp-screening.md (2026-11-17)

## Documents read (open licences, 14 Dec 2026)

Picked by stage from a pile of public agent-skill files; the section named is the passage to open.

- turnover: https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/runtime-assembly/virtual-production-icvfx/SKILL.md (MIT), section "Color Pipeline, OCIO, and LED Reality"; https://github.com/LeoYeAI/agent-master-skills/blob/HEAD/skills/oiiotool/SKILL.md (MIT), section "OCIO / ACES Configuration"
- matchmove: https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/post-production/vfx-compositing/SKILL.md (MIT), section "Tracking, stabilization, and matchmove"; https://github.com/devanshutak25/3d-resources/blob/HEAD/README.md (CC0-1.0), section "Tools, Pipeline &amp; Utilities"
- roto-prep: https://github.com/rebuildup/design-skills/blob/HEAD/skills/compositing/SKILL.md (MIT), section "Adobe After Effects — Track mattes"; https://github.com/scenario-labs/skills/blob/HEAD/skills/dcc/after-effects/scenario-after-effects-compositing/SKILL.md (MIT), section "4. Core matte and holdouts"
- animation-fx: https://github.com/sideshowroberto/vfx-agent-toolkit/blob/HEAD/plugins/blender-vfx/skills/blender-physics-simulation/SKILL.md (MIT), section "Blender Physics Simulation - traps"; https://github.com/jame581/GodotPrompter/blob/HEAD/skills/particles-vfx/SKILL.md (MIT), section "GPU vs CPU Particles"
- lighting: https://github.com/sickn33/agentic-awesome-skills/blob/HEAD/skills/photographing-software/SKILL.md (MIT), section "4. Light it with a real room"; https://github.com/scenario-labs/skills/blob/HEAD/skills/dcc/blender/scenario-blender-lighting-rendering/SKILL.md (MIT), section "Lighting, rendering and compositing"
- compositing: https://github.com/dcc-mcp/dcc-mcp-blender/blob/HEAD/src/dcc_mcp_blender/skills/blender-compositor/SKILL.md (MIT), section "blender-compositor"; https://github.com/pjt222/agent-almanac/blob/HEAD/i18n/de/skills/render-blender-output/SKILL.md (MIT), section "Schritt 3: Compositing konfigurieren"
- review: https://github.com/scenario-labs/skills/blob/HEAD/skills/game-engines/godot/scenario-godot-vfx/SKILL.md (MIT), section "Quality gates"; https://github.com/scenario-labs/skills/blob/HEAD/skills/dcc/after-effects/scenario-after-effects-vfx/SKILL.md (MIT), section "Quality gates"
- deliver: https://github.com/RobLe3/cc-blender-skill/blob/HEAD/plugin/skills/blender-export/SKILL.md (MIT), section "Recipe 10 — Multires: bake to the cage, then export"; https://github.com/sideshowroberto/vfx-agent-toolkit/blob/HEAD/plugins/vfx-core/skills/wrap-session/SKILL.md (MIT), section "5. Handoff Plan"
- breakdown, layout: no open-licence document from the pile yet.
