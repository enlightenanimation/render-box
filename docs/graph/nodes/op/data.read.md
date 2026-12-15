# data.read

Render Box operation · `op:data.read`

Reads a scientific dataset into plain arrays so a later step draws numbers, not a file format.

- Source: ops.py (OPS['data.read'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: data.read, 读取科学数据文件

## Guidance

Reads a scientific dataset into plain arrays so a later step draws numbers, not a file format. data is a NetCDF file (classic or 64-bit offset through SciPy; NetCDF-4 through h5py), any HDF5 file (.h5, .hdf5, .he5), a DICOM file (.dcm) or a .zip of DICOM slices, or a GeoTIFF. The format is found from the file's first bytes. NetCDF and HDF5: every numeric variable (or those named in variables, HDF5 paths without the leading slash), with CF packing undone: _FillValue and missing_value to NaN, then valid_min, valid_max and valid_range, _Unsigned, and scale_factor and add_offset; dimension names from NetCDF dimensions or HDF5 dimension scales; text variables are named in skipped. DICOM: implicit or explicit VR, deflated, big endian or RLE Lossless; the largest series in the zip becomes one volume (z, y, x) ordered by Image Position (Patient) along the slice normal, rescaled by slope and intercept (Hounsfield units for CT), with spacing_mm, origin, orientation, the window and the slice-gap spread; JPEG, JPEG-LS, JPEG 2000 and HTJ2K pixel data are refused by name (convert to explicit VR little endian first). GeoTIFF: the raster with its georeference and no-data as NaN. stride (default 1) keeps every n-th value on every axis. At most 268 million values a call: name variables or raise stride. Writes out/arrays.npz (float32, float64 kept) and out/data.json (format, each variable's shape, dims, units, long_name, the CF steps applied, min, max, mean and NaN share, global attributes, skipped with reasons). Best for a NetCDF climate field, an HDF5 simulation output or a CT or MRI series on its way to a chart, a volume or an animation. Not for a robot demonstration dataset: use dataset.read; not for elevation to build a landscape: use procgen.terrain with dem. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for NetCDF, HDF5, DICOM or GeoTIFF data turned into arrays. Not for tables in CSV or spreadsheets: use dataset.read.

## Choice

- Best for: NetCDF, HDF5, DICOM or GeoTIFF data turned into arrays
- Not for: tables in CSV or spreadsheets
- Instead: `dataset.read`
- Costs: cpu on cpu, start 45.0 s, 2.0 s per call (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['data.read'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['data.read'] params and guidance
- Evidence (instead, row): ops.py OPS['dataset.read'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row data.read: writes out/data.json
- uses [h5py](../tool/h5py.md) (`tool:h5py`): ops.py row data.read: its guidance names h5py
- uses [scipy](../tool/scipy.md) (`tool:scipy`): ops.py row data.read: its guidance names scipy

## Linked from

- [render-box-scientific-dataset-visualization](../skill/render-box-scientific-dataset-visualization.md) (`skill:render-box-scientific-dataset-visualization`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [NetCDF Climate and Forecast (CF) Metadata Conventions](https://cfconventions.org/cf-conventions/cf-conventions.html) · Reviewed 2026-12-14 · data.read applies _FillValue, missing_value, the valid range, _Unsigned and then scale_factor and add_offset in the order the conventions give for packed data.
  **Limit** · Grid mappings, cell methods and bounds variables are carried as attributes, not applied.
- [DICOM PS3.5 Data Structures and Encoding](https://dicom.nema.org/medical/dicom/current/output/html/part05.html) · Reviewed 2026-12-14 · data.read reads the implicit, explicit, deflated and big-endian transfer syntaxes and RLE Lossless (annex G) with the standard library.
  **Limit** · JPEG, JPEG-LS, JPEG 2000 and HTJ2K pixel data are refused by name; enhanced multi-frame functional groups are not read for geometry.
- [h5py dimension scales](https://docs.h5py.org/en/stable/high/dims.html) · Reviewed 2026-12-14 · NetCDF-4 and HDF5 variables take their dimension names from attached dimension scales.
  **Limit** · Compound, string and reference datasets are named in skipped.
