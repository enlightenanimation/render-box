# Sources

Every sentence in this skill is our own. Sources below were read for method; nothing was copied.

- Murch's Rule of Six, course wiki, https://cloud.wikis.utexas.edu/wiki/display/rtf318/Murch%27s+Rule+of+Six, licence unstated: the six things a cut serves and their order (emotion 51%, story 23%, rhythm 10%, eye-trace 7%, screen plane 5%, 3D space 4%).
- Stephen Follows, average shot length by genre, https://stephenfollows.com/many-shots-average-movie/, licence unstated: genre ASL means (action 4.0 s, drama 14.8 s), and that a genre mean is not a target for a short.
- Cinemetrics article on shot length, https://cinemetrics.uchicago.edu/article/5dcb488e-0f5c-4a5c-824b-a052518861ba, licence unstated: recent films at 4 to 6 s per shot, track the median and spread rather than the mean, shots lengthening near a climax.
- PremiumBeat, editing a film to music, https://www.premiumbeat.com/blog/how-to-edit-a-film-to-music-without-it-becoming-a-music-video, licence unstated: cut near beats rather than on them, save exact sync for one or two moments.
- OpenTimelineIO, https://github.com/AcademySoftwareFoundation/OpenTimelineIO, Apache-2.0: the timeline structure (tracks, clips, gaps, transitions that add no length, source ranges) read by edit_check.py.
- PySceneDetect, https://github.com/Breakthrough/PySceneDetect, BSD-3-Clause: shot-boundary detection on the rendered cut.
- Timeline-Bench, https://arxiv.org/abs/2609.35143, licence unstated: agents check renders for defects but do not judge editing craft; most failures are quality failures.
- MEDit-Bench, https://arxiv.org/abs/2607.25300, licence unstated: an LLM judge of narrative quality showed severe position bias, hence both orders in every pairwise vote.
- VEBench, https://arxiv.org/abs/2605.03276, licence unstated: models are weak at boundary detection, so cuts are measured, not judged.
- EditDuet, https://arxiv.org/abs/2509.10761, CC BY-NC-ND 4.0 (method reference only): an editor agent and a critic agent looping over a timeline.
- MakeMyClip editor, https://github.com/MakeMyClip/editor, MIT: frames either side of each cut as a contact sheet, and a clipped-word check from word times.
- video-use, https://github.com/browser-use/video-use, MIT: a timeline picture with filmstrip, waveform and word labels, checked at every cut.
- reverse-any-video skill, https://github.com/heygen-com/hyperframes/tree/main/skills/reverse-any-video, Apache-2.0: list cuts, rebuild, render at the original fps and diff cut by cut before fixing once.
- Viggle Remake, https://huggingface.co/Viggle/Viggle-Remake, code Apache-2.0, weights under their own licence (method only): fix one key frame and keep camera, timing and audio instead of regenerating a shot.
- vidscribe, https://github.com/SamuelZ12/vidscribe, MIT: contact sheets indexed to the words being spoken, so a text-only agent knows which frame to inspect.
- Invideo FAQ on editing AI clips, https://invideo.io/faq/how-do-you-edit-ai-generated-video-clips-into-a-short/, licence unstated (vendor): cut during strong foreground motion; generated clips need trimming to their peak.
- whisper.cpp, https://github.com/ggml-org/whisper.cpp, MIT: word times for E02 through `audio.transcribe`.
