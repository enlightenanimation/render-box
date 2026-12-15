# Worked source: Painted, watercolour and matte, first test

Written, not run.

## What runs it
One `sandbox.run` call: `entry: paint.py`, `runtime: "python"`, `outputs: "declared"`,
`paths: ["out/painted.png", "out/flat.png"]`. It needs only numpy and Pillow, which the python runtime has.

## What the file does
`paint.py` draws three depth layers (sky, hill, tree) twice: once flat, once as watercolour. The watercolour version
wobbles each shape's edge, darkens a band just inside the edge where pigment would pool, adds fine granulation,
makes far layers lighter and greyer, multiplies each wash over the paper, adds paper grain at 20 %, and leaves a
bare paper border. Every random value comes from one fixed seed.

## What the three checks measure
1. `media.probe`: `out/painted.png` is 512 by 320.
2. `measure.visual` with `expect: "changed"`, `min_changed: 0.3`: the treatment changes at least 30 % of pixels
   against the flat picture.
3. `measure.replay` in `exact` mode: the seeded script writes the same bytes twice.

## What it does not test
`matte.render`, the operation that moves a camera over painted layers. Its scene file needs its own test, built from
the live skill `render-studio-assets-matte`. Paper white share and edge darkening are not measured by any operation
today; a later version of this script should print them.
