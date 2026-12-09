# Browser game invariants, visual and FPS suite

Verifier · `verifier:browser-game-invariants-visual-and-fps-suite`

Dependency-free Chrome DevTools suite for browser games: boot tests, seven gameplay invariants (scoring, death, buttons, text dump of game state, design intent, entity audit, mute), masked screenshot baselines, seeded clock and random, FPS tests.

- Source: https://github.com/PlayableIntelligence/game-creator/blob/53676bd2a524989745ce7cbd4128c17e8a20dd3d/skills/game-qa/SKILL.md
- Also called: game qa, game visual regression, gameplay invariants, render_game_to_text

## Links

- alternative to [Protect chosen game states with screenshot baselines](../method/protect-chosen-game-states-with-screenshot-baselines.md) (`method:protect-chosen-game-states-with-screenshot-baselines`): adds invariants and FPS checks beside screenshots
- part of [game-creator](../repo/playableintelligence--game-creator.md) (`repo:playableintelligence/game-creator`)
- uses [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`)
- verifies [interactive.play](../op/interactive.play.md) (`op:interactive.play`)
