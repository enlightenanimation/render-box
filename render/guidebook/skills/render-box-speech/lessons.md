# Lessons

When a dialogue or lip-sync gate fails for a reason this skill did not warn about, add one line below as a rule, its
reason and the gate that taught it (for example: "Give Rhubarb the line text with numbers spelled out: a digit cost
two cues, voice gate d07 r1"). Keep only rules that still hold, and prune the list at each release.

## Rules

## Choosing and checking image components

With an authorized voice reference, OpenVoice V2 uses the converter weights to transfer timbre. Match levels and check both the words and speaker similarity. If the result drops a word, compare the source read, the `sentencepiece` tokenization where used and the final alignment before changing the reference.
