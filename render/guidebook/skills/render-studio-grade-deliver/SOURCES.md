# Sources

Every sentence in this skill is our own. Sources below were read for method and numbers; nothing was copied.

- AgX (EaryChow fork of sobotka/AgX), https://github.com/EaryChow/AgX, licence not stated on the page (method only, nothing re-hosted): AgX forms unbounded render data into a display image once; generated video is already display-referred, so it never goes through it.
- Blender manual, colour management and Cycles sampling, https://docs.blender.org/manual/en/latest/render/color_management.html, CC BY-SA 4.0 (facts only, no text reused; pages were blocked, read through search summaries): AgX is the default view transform since 4.0; adaptive sampling and the OIDN denoiser for finals.
- OpenImageDenoise, https://github.com/OpenImageDenoise/oidn, Apache-2.0: the denoiser Blender bundles for CPU finals.
- OpenColorIO, https://github.com/AcademySoftwareFoundation/OpenColorIO, BSD-3-Clause: colour transforms in the open image, for checking a render's view transform.
- colour-science, https://github.com/colour-science/colour, BSD-3-Clause: reference colour maths in the open image (grade.py carries its own small sRGB to Lab and CIEDE2000).
- ASC CDL summary, https://en.wikipedia.org/wiki/ASC_CDL, CC BY-SA 4.0 (facts only, no text reused): slope, offset, power and saturation as the grade's four numbers.
- FFmpeg lut3d, colorspace and zscale filters, https://ffmpeg.org/ffmpeg-filters.html, FFmpeg is LGPL-2.1-or-later (documentation licence not stated): applying a .cube LUT and converting colour tags.
- libvmaf, https://github.com/Netflix/vmaf, BSD-2-Clause-Patent: VMAF of the delivered encode against the lossless master.
- create-blender-story-video, https://github.com/yoruuuchan/create-blender-story-video, MIT: final QA decodes the whole film and binds the report to the file's hash; a shot counts only after its frame sequence is verified.
- SageCut, https://github.com/levantolabs/sagecut-release, MIT: measure every frame first, send only flagged frames to an expensive reviewer, finish with a human review.
- Home-DV look prompt breakdown (a social post), licence unstated (method only): camera defects (shake, focus hunting, exposure jumps) as a deliberate, listed look, here added deterministically in the grade.
- Bus stop in five render styles (a social post, using spektrafilm, GPL-3.0, which is never linked or installed): style as a swap of material, light and grade over frozen geometry.

## Lane and field notes

Every note is in our own words. A source with no stated licence gave facts only.

- **scenario-labs/skills/skills/scenario-video-color-grade/SKILL.md (MIT)**, https://github.com/scenario-labs/skills: notes in `field-notes.md`.
- **isaacrowntree/color-grade-ai/SKILL.md (MIT; also mirrored as VisualxIntelligence/motion-tools-and-skills color-grade)**, https://github.com/isaacrowntree/color-grade-ai: notes in `field-notes.md`.
- **palmier-io/palmier-skills/skills/color-grading/SKILL.md (Apache-2.0)**, https://github.com/palmier-io/palmier-skills: notes in `field-notes.md`.
- **damionrashford/media-os/skills/ffmpeg-lut-grade/SKILL.md (MIT)**, https://github.com/damionrashford/media-os: notes in `field-notes.md`.
- **jenkinsm13/resolve-mcp/skills/color-assist and match-reference (MIT)**, https://github.com/jenkinsm13/resolve-mcp: notes in `field-notes.md`.
- **calesthio/generative-media-skills color-grading-finishing SKILL.md (MIT)**, https://github.com/calesthio/generative-media-skills: notes in `field-notes.md`.
- spectral_film_lut (Jan Lohse, MIT; 0.18.14, 8 Nov 2026, first 2024): https://github.com/JanLohse/spectral_film_lut
