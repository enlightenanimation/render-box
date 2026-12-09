# Find stretches where an animated stage does not change

Verifier · `verifier:find-frozen-stage-stretches-by-frame-differencing`

Seek each beat at a fixed step, difference frames with jitter off, and list stretches whose change stays under a threshold, catching motion drawn once at a fixed phase.

- Source: https://github.com/DozenTwelve/Papermorph/blob/f8b453fbeee73e9d8c8d365dd6a9be3169b0ab34/.claude/skills/papermorph/scripts/still.py
- Also called: dead frame detector, frozen animation, static stretch check

## Links

- part of [Papermorph](../repo/dozentwelve--papermorph.md) (`repo:dozentwelve/papermorph`): verifier:find-frozen-stage-stretches-by-frame-differencing locator names 'dozentwelve papermorph'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): read in dozentwelve/papermorph at f8b453fbeee7: .claude/skills/papermorph/references/core/review.md names 'playwright'
