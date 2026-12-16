# Stage 8, `rig-removal`: rigs out, light steady

**For.** Remove the stands and rods that held the puppet in the air, and take out the light flicker every real
stop-motion set has, so the shot reads as a puppet moving on its own in steady light.

**Takes.** From `shoot`: frames, sheet, plate and masks.

**Makes.** `shots/<shot>/clean/0001.png` and on, rigs removed; `shots/<shot>/final/0001.png` and on, deflickered;
`shots/<shot>/rig.json`: which method each frame used and the check numbers.

**How.** Clean plate first: where the rig crosses only the set, lay the plate behind the puppet: the frame's puppet
(its mask without the rig) over the plate. Where a rig crosses the puppet itself or the plate does not fit, paint it
out with `video.inpaint` (the rig's mask, `grow` 4) or `image.inpaint` for a single frame. Then deflicker:
`stop_check.py deflicker` scales each frame by its static region's brightness against the shot's median.

**Operations.** `ffmpeg.run` (overlay of the puppet over the plate, with `alphamerge` from the puppet's own mask, never the
rig's: the check's masks below cover puppet and rig together); `video.inpaint`
for what the plate cannot cover (it reports flicker inside the filled hole); `image.inpaint` for one frame;
`video.segment` if the masks need redoing.

**Settings that matter.** Masks grown a few pixels past the rig; the plate from the same camera and light, never a
later one; deflicker after rig removal and before the grade.

**Check that ends the round.** `stop_check.py measure shots/<shot>/final --static static.png --plate plate.png
--mask-dir shots/<shot>/masks --sheet shots/<shot>/sheet.json`: flicker at most 0.4 per cent, every frame within
2 per cent of the plate outside its mask, and the sheet still holds (rig removal and deflicker kept every pose
still). Then flip between a frame before and after: no rig, no smear.

**World holds after.** Clean, deflickered frames per shot and the record of how each was made.

**Usual failures.** A plate shot after the camera moved (the plate check fails everywhere); a mask that misses the
rig's shadow; deflicker run before rig removal, so the painted area flickers; inpaint smears on a moving puppet.

**Hosted.** Code route; LaMa runs on the open engine.

**Ask the index.** "How do I remove a rod from a stop-motion shot?" "How do I take light flicker out of a shot?"

**Sources.** `SOURCES.md`: practice on shooting the clean plate from the same position and putting it behind the
cut-out figure; an open deflicker tool's method (per-frame brightness matched to a rolling target).
