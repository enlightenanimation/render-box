# Lessons

These rules come from the hosted connector's listing and from one earlier trial, not yet from runs of this skill.
When a run fails for a reason this skill did not warn about, add one line below: the rule, its reason and the check
that taught it. Keep only rules that still hold, and prune the list at each release.

## Rules

- Animating one still portrait to speak gave a face that talked without turning: it read as fake. Generate the performance; lip sync only repairs words on moving footage.
- A generator brief with no modality and mode was routed to a mode that refuses reference images. Name the modality and the mode (r2v) in the brief.
- Practice read by the practice dig (14 December 2026): a board with no time range per panel is read as a style picture; frames sent as references are not held like frame slots; long last-frame chains drift by about the eighth shot, so re-anchor from the sheet every three or four. Source: the dig's storyboard-to-shots, first-and-last-frame and consistency rows.
- Edit rung before a new take: keep the last good version and name what is wrong, what is wanted and what must not change; one correction at a time, and after about four stacked corrections go back, since consistency falls. Check: difference frames outside the edited region against the original, then the identity sweep. Source: https://www.reddit.com/r/VEO3/comments/1yhwcrs/i_produced_6_vertical_shorts_with_recurring/
- Still first: fix the keyframe by an image edit, then regenerate only that shot; for one object use a masked fill, for one bad moment a time-span retake. Source: https://www.reddit.com/r/StableDiffusion/comments/1yheqwr/image_to_video_from_a_ruined_photo_repair_it/
- Draft small, choose takes, upscale after with a temporal (video) upscaler; upscalers hurt faces and lettering first, so judge crops at 100 per cent and frame pairs for texture jumps, mostly in the first half second, then judge again after the platform re-encodes. Re-set text in code rather than upscale it. Source: https://www.reddit.com/r/VEO3/comments/1ygrs6j/veo_31_fast_sudden_texture_change_approximately/
- First and last frame shots from passed board frames matched them at both ends (SSIM 0.85 to 0.93 against 0.29 for an unrelated frame). One call returned no video and was refunded; the same request passed on the second try. Source: proof run on an invented robot, 14 December 2026.
