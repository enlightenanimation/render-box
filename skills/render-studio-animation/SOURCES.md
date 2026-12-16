# Sources: render-studio-animation

Every sentence in this skill is our own. Nothing below was copied; each line says what was learned and under what terms.

- Rhubarb Lip Sync 1.14.0, https://github.com/DanielSWolf/rhubarb-lip-sync, MIT (bundled PocketSphinx under BSD-style terms): the mouth letters A to H and X and the sounds each covers, the JSON output, the dialogue-text option and the phonetic recogniser; in the open image's light set, amd64 only.
- ARKit blend shape locations, https://developer.apple.com/documentation/arkit/arfaceanchor/blendshapelocation, Apple developer documentation terms: the 52 coefficient names in 0 to 1, and that a cartoon face can work from jaw open and the two blinks; we use the names only, as shape-key names.
- MediaPipe, https://github.com/google-ai-edge/mediapipe, Apache-2.0: the Face Landmarker in the image, whose mouth opening the kit's lip-sync check can read when a face has no rig curves.
- dylantarre/animation-principles, https://github.com/dylantarre/animation-principles, MIT per its README (licence text not read): that principles help an agent most as numbers chosen by context (frames of anticipation, overshoot, easing); no skill text taken.
- keijiro/PuppetTest, https://github.com/keijiro/PuppetTest, CC0: layered sine waves plus noise on a rig's targets as cheap, seeded motion, used here for moving holds.
- apekshik/anymachine, https://github.com/apekshik/anymachine, MIT per its README: verifying rigged motion with numbers (foot slip, re-import) rather than by eye.
- Blender, https://www.blender.org, GPL, run as a separate program: the bpy calls for frame stepping, bone world positions and shape-key values.
- HyperFrames, https://github.com/heygen-com/hyperframes, Apache-2.0: a page seeked frame by frame and captured, the basis of the 2D route.
- Bone-2D, https://github.com/iamgatz/Bone-2D, MIT: a cut-out rig format to read for ideas; not installed.
- Spine runtimes (for example https://github.com/pixijs/spine), the vendor's own runtime licence: avoided, since it requires a paid editor licence.
- Craft numbers (anticipation, holds, blinks, saccades, mouth co-articulation) come from the pipeline's own face-rig and 2D research; they are starting values to calibrate, not published standards.

## Lane and field notes

Every note is in our own words. A source with no stated licence gave facts only.

- **EL4CTEO/blender-skills/skills/blender-facial-shapekeys/SKILL.md (MIT)**, https://github.com/EL4CTEO/blender-skills: notes in `lane-facial-animation.md`.
- **mikersays/mikersays-plugins/plugins/lipsync/skills/lipsync-plan/SKILL.md (MIT)**, https://github.com/mikersays/mikersays-plugins: notes in `lane-facial-animation.md`.
- **CharlesHoskinson/selune/skills/jenevelle-v4/facial-lipsync/SKILL.md (Apache-2.0)**, https://github.com/CharlesHoskinson/selune: notes in `lane-facial-animation.md`.
- **SummerEngine/summer/plugins/claude/skills/facial-and-lipsync/SKILL.md (MIT)**, https://github.com/SummerEngine/summer: notes in `lane-facial-animation.md`.
- **arjun988/blender-skills/.claude/skills/cloth-sim (MIT; copies in huytran1120/vie-agentic-skills and sickn33/agentic-awesome-skills)**, https://github.com/arjun988/blender-skills: notes in `lane-cloth-animation.md`.
- **akillness/jeo-skills/.agent-skills/unirig/SKILL.md (MIT)**, https://github.com/akillness/jeo-skills: notes in `lane-complex-rigging.md`.
- **https://www.youtube.com/watch?v=e_COc0ZVHr0 (YouTube standard licence: cite, copy nothing)**: notes in `lane-complex-rigging.md`.
- **TIGER-AI-Lab/TheoremExplainAgent (MIT)**, https://github.com/TIGER-AI-Lab/TheoremExplainAgent: notes in `field-notes.md`.
