# Inspect saved contact depth by body or geometry

Use [contact_depth.py](contact_depth.py) locally with a trusted rigid MJCF model and its original saved states.
The standard replay reports the deepest penetration in the whole scene. Its contact events name pairs at onset
but omit depth. This optional script attributes overlap after collision detection, leaving the original collision
filters, constraints, model, meshes and trace untouched. It adds no hosted operation.

## Use

Use a local Python environment with MuJoCo and NumPy. The example assumes metre-based geometry, elapsed seconds
and a body named `carrier`. Run from the folder containing the helper.

```sh
python -IB contact_depth.py model.xml rows.npz --body carrier --tolerance-m 0.002
python -IB contact_depth.py model.xml rows.npz --geom pad --row-id r0
```

The result goes to standard output. Keep it separate from the source bundle and private if it contains task data.
Use one exact case-sensitive body or geom name. Body scope includes only geoms attached directly to that body.
Choose a child separately. A pair qualifies when either geom belongs to the selection.

- Supply `--report report.json` from the matching measurement to check the root XML and trace file hashes.
- With the original simulation report, supply both `--report report.json --measures measures.json`. This checks
  the root XML hash and the recorded digest of all trace arrays plus the original measures bytes.
- Without a report, `binding` is `unverified`. Matching hashes do not authenticate a report or cover referenced
  meshes and includes. Keep the original asset tree and simulator version. A shape match cannot prove lineage.

## Read the result

Each row gives its deepest overlap in metres, the first sampled time of that peak in seconds and counts of
samples with penetration and with depth strictly above the tolerance. Each geom pair also gives the first
and last sampled overlapping states. A pair can separate and reappear between those times. Multiple contact
points at one sample count once for that pair. Simultaneous pairs count once for the row. A row with no
overlap has zero depth, a null peak time and no pairs.

The script resets scratch data, restores each saved position and velocity, and runs only MuJoCo's position
pass. It measures the negative part of signed contact distance. A zero distance or positive margin contributes
nothing. No simulation step, rendering, remote lookup or control policy is involved. These are sampled replay
measurements. They cannot prove the onset time, duration, impulse, safety or a lack of contact between samples.
Solver precision, different collision implementations and omitted runtime state can change the result.

Use trusted local inputs only. Stop if runtime geometry, collision settings, included files or model parameters
changed. The helper rejects mocap, flex, plugins, disabled contact detection, divergent rows, bad dimensions,
invalid quaternions and nonfinite states. It accepts up to 128 MiB of unpacked trace arrays. Above 256 rows
select one row. A result is limited to 4,096 penetrating pairs per row and 8,192 in total.
