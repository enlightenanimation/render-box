# Limit interaction after a constraint edit until lengths are remeasured

Method · `method:limit-interaction-after-a-constraint-edit-until-lengths-are-remeasured`

Changing a rest distance can expose an insufficient solve budget even when the preceding motion was stable.

- Source: docs/methods-simulation-physics.md#limit-interaction-after-a-constraint-edit-until-lengths-are-remeasured
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-simulation-physics.md#limit-interaction-after-a-constraint-edit-until-lengths-are-remeasured)

## Decide

Keep target link lengths in editable data. Compare the residual after one sweep and after the intended iteration budget, with identical input positions.

## Expected artifact

The accepted step meets its declared residual threshold and the fixed endpoint remains unchanged. The one-sweep control shows an error marker rather than an apparently final diagram.

## Check

Shorten the middle segment of a toy chain fixed at one end. Record the declared new length and the measured length after one, four and sixteen sweeps.

## Failure clue

The one-sweep control shows an error marker rather than an apparently final diagram.

## Provenance

[subprotocol/verlet-js pinned source](https://github.com/subprotocol/verlet-js/blob/3293d409aafe3adfd56811849b9168cb84599c28/lib/constraint.js) · [Rights](https://github.com/subprotocol/verlet-js/blob/3293d409aafe3adfd56811849b9168cb84599c28/LICENSE) (MIT)
