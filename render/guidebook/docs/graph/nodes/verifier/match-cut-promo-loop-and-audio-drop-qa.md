# Loop-seam PSNR, anchor and audio-drop QA for a match-cut promo

Verifier · `verifier:match-cut-promo-loop-and-audio-drop-qa`

Scripted gate for a looping promo: last-to-first frame PSNR, contact sheet of anchors, the loudness drop at the cliff stop, overall loudness and one rotation direction.

- Source: https://github.com/win-hao/music-mv/blob/cb36ccb0b01bd2382f74c4fe08df06634f1c7ba3/claude-promo/scripts/qa_check.py
- Also called: loop psnr check, promo qa

## Links

- part of [music-mv](../repo/win-hao--music-mv.md) (`repo:win-hao/music-mv`): graph-locators.json: definition read in win-hao/music-mv at cb36ccb0b01bd2382f74c4fe08df06634f1c7ba3, claude-promo/scripts/qa_check.py
- verifies [MP4](../format/mp4.md) (`format:mp4`): read in win-hao/music-mv at cb36ccb0b01b: claude-promo/SKILL.md names 'mp4'
- verifies [Cut a one-frame match-cut promo on a fixed geometric anchor](../method/geometric-anchor-match-cut-promo.md) (`method:geometric-anchor-match-cut-promo`): read in win-hao/music-mv at cb36ccb0b01b: claude-promo/SKILL.md names 'concentric circle match cut'
