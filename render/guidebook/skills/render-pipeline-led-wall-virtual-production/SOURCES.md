# Sources

Every sentence in this skill was written for it; nothing is copied. Operation names and parameters come from this
repository's own operation table (Apache-2.0). A source is listed only when its page was fetched and the passage
read; dates and audience are given where the page shows them.

## Practice (repositories), read 14 Dec 2026

- https://github.com/Netflix/OpenVPCal (Apache-2.0, 145 stars, no date shown): calibration capture order, warm-up,
  exposure on the 17/18/19 per cent patches, T4 to T8, defocus to avoid moire, about 10 frames a patch, playback
  without blending or looping, OCIO or 3D LUT export, verify; a bad capture means reshooting. Used in `calibration`.
- https://github.com/ItzMorphineTime/LED_Configurator (Apache-2.0, 2 stars): wall sections by columns, rows, panel
  size, pixels per panel and curvature; camera focal length and pose; the camera's safe zone computed and exported.
  Used in `visualisation`.
- https://github.com/lsuxrstudio/xrstudioguides/blob/main/ndisplay5-config/README.md (no licence shown, cited only):
  importing a wall mesh, one cluster node, the wall region from tiles and pixels per tile, an ICVFX camera with the
  real sensor and lens whose inner frustum follows it. Used in `visualisation`.
- https://github.com/RoyRoden/PerspectiveProjection (Unlicense, 64 stars): off-axis projection for an LED backdrop;
  render texture at the screen's aspect, physical size entered, tracked camera field of view matched to the lens,
  tracker-to-lens offsets; the author says not for production. Used in `visualisation`, `prelight` and `shoot`.

## Studio material (read by the pipeline-sources thread, 14 Dec 2026)

- Netflix Partner Help Center: virtual production context https://studiopartner.netflix.net/studio/virtual-production-context ;
  plate capture https://studiopartner.netflix.net/studio/branded-plate-capture-and-conform ; on-set infrastructure
  https://studiopartner.netflix.net/studio/branded-on-set-infrastructure ; common challenges
  https://studiopartner.netflix.net/studio/branded-common-vp-challenges-and-potential-solutions
- Epic Games, The Virtual Production Field Guide v1.2 (2019):
  https://www.roevisual.com/uploads/files/unrealengine-vpfieldguide-vp-field-guide-v1.2.02.pdf
- Epic Games, In-Camera VFX Best Practices:
  https://dev.epicgames.com/documentation/en-us/unreal-engine/in-camera-vfx-best-practices-in-unreal-engine

## Gaps (marked, not invented)

- Forum practice (Reddit) is being gathered by the social threads and is not folded in yet.
- Stage safety, rigging weights and power are not turned into stages; physical stage work is outside the harness.
- No source read gives a numeric frustum margin or a calibration tolerance; both are written by the supervisor per job.

## Practice from practitioners (GitHub skill files and Reddit threads, read 14 Dec 2026)

Dates are the source's own; each line restates the practice, never a copied passage.

- Scope and kickoff: Triage shot by shot: what the camera sees of the wall, how far it is, what must change late; size the volume to the widest move. Read: https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/runtime-assembly/virtual-production-icvfx/SKILL.md (2026-07-11); https://www.reddit.com/r/virtualproduction/comments/1ibnplh/made_a_guide_for_how_to_build_led_walls_for_vp/ (2025-01-27); https://github.com/sohrobxyz/moire-lab (2026-10-28)
- Virtual art department: Build for real-time budget against the hardest move; scans and splats shorten environment work. Read: https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/runtime-assembly/virtual-production-icvfx/SKILL.md (2026-07-11); https://x.com/vtuberkaibou/status/2130150713112346729 (2026-12-08); https://github.com/xgrids/LCC-3DGS-Unreal-Plugin (2025-05-30)
- Previs: Board, then animatic, then 3D at the lowest fidelity that answers the question; a virtual camera records human operating. Read: https://github.com/Wavefront-Labs/skills-library/blob/HEAD/skills/creative-arts/film-live-action/directing/storyboarding-and-previs.md (2026-11-17); https://x.com/KakuDrop/status/2129723652858065277 (2026-12-06); https://github.com/PrevisWorld/PrevisWorld (2026-12-01)
- Techvis: Turn the previs move into stage measurements: camera height, lens, wall coverage, rig. Read: https://www.reddit.com/r/virtualproduction/comments/1q7f7l1/for_my_phd_i_built_a_fullconfigurable_sim_for/ (2026-01-08); https://github.com/Wavefront-Labs/skills-library/blob/HEAD/skills/creative-arts/film-live-action/directing/thumbnails-storyboard-artists-techvis-and-postvis.md (2026-11-17); https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/runtime-assembly/virtual-production-icvfx/SKILL.md (2026-07-11)
- Wall content: Content is rehearsed, optimised and locked per shot; flicker-prone detail avoided. Read: https://www.reddit.com/r/virtualproduction/comments/1wz8o6r/we_spent_a_year_building_bioshock_in_unreal_to/ (2026-10-06); https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/runtime-assembly/virtual-production-icvfx/SKILL.md (2026-07-11); https://github.com/ScottKirvan/ICVFX (2023-05-16)
- Colour calibration and wall tests: Calibrate wall to camera with patches, verify by re-shooting; test moire and scan bands with the real camera package. Read: https://github.com/Netflix/OpenVPCal/blob/HEAD/README.md (2023-11-06); https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/runtime-assembly/virtual-production-icvfx/SKILL.md (2026-07-11); https://github.com/stoatworks-labs/pitch (2026-09-23)
- Content ingest and stage setup: Lens files, tracking, timecode and genlock set and recorded before content sign-off. Read: https://www.reddit.com/r/virtualproduction/comments/1r3xg68/follow_fiz_data_to_unreal/ (2026-02-13); https://www.reddit.com/r/virtualproduction/comments/1qf2ton/optitracklivelink_latency/ (2026-01-16); https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/runtime-assembly/virtual-production-icvfx/SKILL.md (2026-07-11)
- Pre-light run-through: Run the shots with final content and fallback; test the look at several exposures. Read: https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/runtime-assembly/virtual-production-icvfx/SKILL.md (2026-07-11); https://github.com/Wavefront-Labs/skills-library/blob/HEAD/skills/creative-arts/film-live-action/color-grading/look-development-references-tests-and-show-lut.md (2026-11-17)
- In-camera capture: Watch the wall through the camera; label takes by capture type; keep clean plates. Read: https://www.reddit.com/r/virtualproduction/comments/1qemrwo/genlocking_issue_video_dropping_in_and_out_for/ (2026-01-16); https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/runtime-assembly/virtual-production-icvfx/SKILL.md (2026-07-11); https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/runtime-assembly/virtual-production-icvfx/SKILL.md (2026-07-11)
- Dailies and fix list: Verify offload, keep tracking and lens data with takes, list shots needing post. Read: https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/runtime-assembly/virtual-production-icvfx/SKILL.md (2026-07-11); https://github.com/Wavefront-Labs/skills-library/blob/HEAD/skills/creative-arts/film-live-action/cinema-cameras/dit-cart-and-on-set-dailies.md (2026-11-17)
- Edit and conform: Ordinary conform from matching reel names; wall takes are labelled so editorial knows which are final-pixel. Read: https://github.com/Wavefront-Labs/skills-library/blob/HEAD/skills/creative-arts/film-live-action/film-editing/picture-lock-and-turnovers.md (2026-11-17); https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/post-production/editing-montage/SKILL.md (2026-07-11); https://www.reddit.com/r/colorists/comments/1yagin6/working_with_a_wide_range_of_shooting_conditions/ (2026-12-01)
- Grade, master and deliver: Correct each shot, then match, then look; QC the final file. Read: https://github.com/Wavefront-Labs/skills-library/blob/HEAD/skills/creative-arts/film-live-action/color-grading/qc-automated-tools-reports-and-dcp-screening.md (2026-11-17); https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/runtime-assembly/virtual-production-icvfx/SKILL.md (2026-07-11); https://www.reddit.com/r/colorists/comments/1wgcklt/shot_matching/ (2026-09-14)

## Documents read (open licences, 14 Dec 2026)

Picked by stage from a pile of public agent-skill files; the section named is the passage to open.

- scope: https://github.com/full-stack-skills/threejs-skills/blob/HEAD/skills/threejs-camera/SKILL.md (Apache-2.0), section "Scope"; https://github.com/full-stack-skills/threejs-skills/blob/HEAD/skills/threejs-math/SKILL.md (Apache-2.0), section "Scope"
- previs: https://github.com/sideshowroberto/vfx-agent-toolkit/blob/HEAD/plugins/comfyui-vfx/skills/previs-anchor-keyframes/SKILL.md (MIT), section "Previs Anchor Keyframes"; https://github.com/sideshowroberto/vfx-agent-toolkit/blob/HEAD/plugins/magnific-vfx/skills/magnific-video-gen/SKILL.md (MIT), section "VFX Previs Workflow"
- techvis: https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/runtime-assembly/virtual-production-icvfx/SKILL.md (MIT), section "LED Stage Planning"
- wall-content: https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/runtime-assembly/virtual-production-icvfx/SKILL.md (MIT), section "nDisplay Geometry, Projection, and Frustums"
- calibration: https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/runtime-assembly/virtual-production-icvfx/SKILL.md (MIT), section "Tracking and Lens Calibration"
- shoot: https://github.com/calesthio/generative-media-skills/blob/HEAD/skills/production/post-production/vfx-compositing/SKILL.md (MIT), section "Lighting, color, and exposure integration"
- edit: https://github.com/dnviti/artcraft-skills/blob/HEAD/skills/filmcraft-video/SKILL.md (MIT), section "FilmCraft video editing"
- grade-deliver: https://github.com/kajisho5/ffmpeg-skill/blob/HEAD/README.md (MIT), section "Does it encode on the GPU?"; https://github.com/clshortfuse/renodx/blob/HEAD/.agents/skills/handle-sdr-tonemap-lut/SKILL.md (MIT), section "Step 7: LUT shader bridge options"
- vad, stage-setup, pre-light, dailies: no open-licence document from the pile yet.
