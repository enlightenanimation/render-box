# Editable previs and performance handoffs

Use the World to author a shot that can be reopened, revised and measured. An external tool can finish the shot
from selected reference artifacts. Keep the previs and the returned candidate at separate paths and assemble the
accepted candidate on the edit timeline. This page describes an integration pattern.

## Keep the shot editable

| Layer | Keep in the World | Check before carrying it forward |
| --- | --- | --- |
| Layout and blocking | Shot ID, stage or scene file, camera and crop, actor positions, duration and rational frame rate. Keep a simple SVG layout or a low-cost 3D animatic. | Read establishing and contact frames. Check the actor's screen position, eyeline, motion direction and framing against the shot brief. |
| Look and visibility | Matte painting, clean plate, character stills, and separate ID, depth or occlusion passes where useful. Record whether each describes a drawing, a projection or measured geometry. | Check a held camera frame and an overlap. Keep a measured surface or rig when the edit depends on physical contact. |
| Shot timing | Source span, frame or sample clock, destination span, handles, and the event that drives the cut or cue. | Record which frames a moved event enters and leaves. Compare with a held frame in the delivered output. |
| Returned candidate | Exact input digests, requested model and options, decoded candidate metadata, and the accepted input and output spans. | Compare the actual returned frames with the authored blocking, look and cuts. Preserve the candidate separately so a new render or provider result can replace it. |

Use only the controls the receiving model documents. An image-to-video call can start from a declared keyframe.
A reference-conditioned route can accept character stills or motion references. A video-to-video edit can use
the rendered animatic as its timed input when the motion and camera should persist. Keep depth, masks and object
IDs for compositing and verification unless the receiving route explicitly accepts them as controls. Camera,
character consistency and contact still need inspection after generation. [Examples of distinct supported input modes](https://docs.dev.runwayml.com/assets/inputs/)

For a shot that can be finished deterministically, keep the Render Box output as a useful branch. For a
shot that benefits from an external edit, start with one short segment around the action. Compare the returned
candidate to the previs at the same first, contact and last frames. Use an edit or composite on only the
affected part once the rest of the shot is accepted.

## Keep the performance separate from the identity

Cast and direct the line before committing to a face or voice treatment. Save a chosen performance with the
spoken text, timing evidence, source audio and a separately edited mix. Track each donor or performer by a
project-local reference to the documented permission for the specific use. Keep personal recordings and
private enrollment material in access-controlled storage. Use the [identity skill](../skills/render-box-identity/SKILL.md)
for the project's consent requirements and the operation's editable outputs.

| Choice | Use and verify |
| --- | --- |
| Record or synthesize a performance | Keep alternate takes and the chosen source WAV. Use a human listening check for delivery, clarity and intent. A matching transcript and duration support that review. |
| Convert a chosen performance | `audio.voice_convert` takes the source performance and an approved reference voice. Keep both references and the converted WAV separate. Check intelligibility, sample count and the measured lag before keeping the original edit marks. |
| Clone a voice for text to speech | Treat provider enrollment and text-conditioned synthesis as their own steps, with the speaker's approved voice reference and the provider's rules. Save the resulting performance and align it as a new take. [Example provider's enrollment rules](https://elevenlabs.io/docs/help-center/product/voices/voice-cloning/can-i-create-a-professional-voice-clone-of-someone-elses-voice) |
| Apply a face treatment | `video.face_replace` can provide editable track, matte and replacement plate outputs. Keep the original shot, track, matte and replacement separately. Check that the intended face stays tracked through the shot and compare the pixels outside the editable matte. |
| Sync the mouth to the chosen dialogue | Animate a rig from the approved dialogue, or use a shot-scoped lip-sync route when the host offers one. The hosted ML set documents `video.lip_sync`. Keep the input shot, selected audio and returned mouth edit separately. Reopen the delivered clip and check short consonant closures, visible drift and held face areas. |
| Compare continuity | Where offered, `video.face_match` and `audio.speaker_match` give similarity measurements for review. Confirm face tracks and listen to the actual take. Treat the measurements as continuity evidence. |

Check the actual host's `ops_list` and read its configured capabilities before choosing a path.
The hosted speech and lip-sync operations have separate availability from the standalone image.
[Documented Render Box operations and limits](ml-models.md#faces-and-voices) · [Voice acting skill](../skills/render-studio-voice/SKILL.md)

## A tutorial that exercises the handoffs

A short scene can use one animated character and one cleared line. Block the camera, reach and pause in a
simple 3D scene, then export a clean plate, the character's ID matte and the approved performance. Assemble
a deterministic baseline first. For an external finish, send a compatible layout or short reference clip
and compare the return with the held camera, actor position, and cut timing. For an identity variant, keep
the cleared original shot and performance, then change one approved segment.

Reopen both versions. An edit to a line should repeat the dialogue and mouth timing checks for that line.
An edit to the matte should repeat the affected face/composite checks. A camera change should reopen the
shot layout and any projected matte. Deliver the editable World and the rendered artifact with their
independent picture, sound and provenance checks. This is a proposed tutorial design.
