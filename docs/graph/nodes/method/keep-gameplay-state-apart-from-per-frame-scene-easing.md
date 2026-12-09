# Keep gameplay state apart from per-frame scene easing

Method · `method:keep-gameplay-state-apart-from-per-frame-scene-easing`

Handlers commit targets to a logged, deterministic game state and never touch the scene; a per-frame script eases the scene toward the state, snaps after setup, and reconciles created or removed objects by id.

- Also called: director actor tick, frame script, state-driven scene

## When to use

Interactive or multiplayer scenes rendered on separate nodes, or replayed from logs.

## Decide

Rules write state; visuals are a function of state computed every frame.

## Inputs

Game state, handlers with deterministic random and time, a frame(f) hook.

## Method

Handler sets a target (e.g. rain 0/1); frame moves the current value toward it at constant speed without overshoot, or snaps when f.snap; add/remove scene objects to match ids in state; store event start time in state and compare with frame time for timed effects.

## Expected artifact

Scene that renders identically from any replayed state.

## Check

Render a saved state on a fresh node: it shows the settled look; replay gives the same frames.

## Failure clue

Handlers mutating the scene so replays diverge; transitions that pop after reconnect.

## Provenance

github.com/meshy-dev/threert .claude/skills/threert-scene-authoring/references/frame-scripts.md

## Links

- alternative to [Unreal Engine](../tool/unreal-engine.md) (`tool:unreal-engine`): same split as UE server gameplay versus client Tick, written as two functions in one scene file
- part of [ThreeRT](../repo/meshy-dev--threert.md) (`repo:meshy-dev/threert`)
