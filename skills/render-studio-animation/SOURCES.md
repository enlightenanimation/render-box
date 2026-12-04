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
