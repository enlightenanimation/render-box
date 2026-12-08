# Direct a Three.js game build through routed specialist skills

Method · `method:direct-a-threejs-game-build-through-routed-specialist-skills`

A director skill owns scope and one consolidated verification pass, loads specialist skills phase by phase (gameplay, graphics, VFX, UI, asset generation, debug, QA), delegates to at most two workers with separate files, and keeps a progress file.

- Also called: game build orchestration, specialist skill routing, threejs game director

## When to use

An agent is asked to build, upgrade or ship a browser game as a whole.

## Decide

The user's wording sets the bar: 'premium', 'AAA' or 'less basic' trigger the full pipeline; a small request gets a small good build.

## Inputs

Request text, existing project, available generation keys.

## Method

1) Classify the bar from the request. 2) Get a playable loop first. 3) Load each specialist skill only when its phase begins. 4) Delegate independent parts with explicit file ownership. 5) Track intent, checkpoints and defects in a progress file. 6) Finish with browser evidence: screenshots, canvas inspection, bot playtest.

## Expected artifact

Playable build plus progress file and QA evidence.

## Check

Bot playtest completes the loop; canvas inspector metrics non-blank; scorecard for premium claims.

## Failure clue

Ending turns with offers to continue instead of doing the next step; loading every reference up front; premium claim without screenshots.

## Provenance

https://github.com/majidmanzarpour/threejs-game-skills/blob/8cbda8bbfeb9b47b4c683bc32edb9bf04e3e16e2/skills/threejs-game-director/SKILL.md

## Links

- part of [threejs-game-skills](../repo/majidmanzarpour--threejs-game-skills.md) (`repo:majidmanzarpour/threejs-game-skills`)
- requires [three](../tool/three.md) (`tool:three`)

## Linked from

- [Direct Blender asset work through a routed specialist skill pack over MCP](direct-blender-asset-work-through-a-routed-specialist-skill-pack-over-mcp.md) (`method:direct-blender-asset-work-through-a-routed-specialist-skill-pack-over-mcp`) alternative to this
- [Route a game request by engine fingerprint to a minimal skill set](route-a-game-request-by-engine-fingerprint-to-a-minimal-skill-set.md) (`method:route-a-game-request-by-engine-fingerprint-to-a-minimal-skill-set`) alternative to this
- [Three.js game canvas inspection, bot playtest and visual regression](../verifier/threejs-game-canvas-inspection-and-bot-playtest.md) (`verifier:threejs-game-canvas-inspection-and-bot-playtest`) verifies this
