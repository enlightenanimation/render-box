# Lessons

These rules come from the hosted connector's listing and from one earlier trial, not yet from runs of this skill.
When a run fails for a reason this skill did not warn about, add one line below: the rule, its reason and the check
that taught it. Keep only rules that still hold, and prune the list at each release.

## Rules

- Animating one still portrait to speak gave a face that talked without turning: it read as fake. Generate the performance; lip sync only repairs words on moving footage.
- A generator brief with no modality and mode was routed to a mode that refuses reference images. Name the modality and the mode (r2v) in the brief.
- Keep one voice per character for the whole film; pitch drifts on a designed voice or a new model version, so check speaker match on every line. Source: the practice dig's voice rows, e.g. https://github.com/klakix-ai/ai-video-skills/tree/main/skills/ai-video-dialogue-and-voice
- A sung piece starts from the song and a clean vocal stem; the clips are then driven by that stem, never the reverse. Source: https://www.reddit.com/r/StableDiffusion/comments/1ykazwb/how_i_made_a_full_3minute_ai_lipsync_music_video/
- Every shot brief says no background music, and the clip's own sound stays only as the sync bed; score is generated apart and screened by measurement for key, pulse and brightness, since the model may ignore what was asked. Source: https://www.reddit.com/r/VEO3/comments/1xjjt4a/from_visual_bible_to_veo_3_dialogue_the_full/
- Generated sound can stop hard at a clip's end: split stems and lay a longer track across the cut; mix effects on cuts and music under speech to about -14 LUFS, then measure loudness. Source: https://x.com/MetaPuppet/status/1954254551038750760
- Effects: two or three takes each, one bed reused per place; listen at every contact, where odd sounds appear. Replace rung: library or recorded effects under CC0. Source: https://www.reddit.com/r/ElevenLabs/comments/1ydkwkn/i_made_a_42episode_fullcast_fantasy_audio_drama/
- A 30 s instrumental asked as exact came back 63.5 s at -12.3 LUFS; cut to 30 s with a fade it measured -13.3 LUFS. Probe every generated track's length. Source: proof run on an invented robot, 14 December 2026.
