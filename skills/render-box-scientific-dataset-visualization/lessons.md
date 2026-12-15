# Lessons

These rules come from published practice and from reading the tools; the take named last was run through the judge. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Fix the colour range once from the whole dataset. Otherwise: rescaling per frame; colours stop meaning values and a viewer reads change that is not there. Source: https://matplotlib.org/stable/users/explain/colors/colormaps.html
- Use a perceptually uniform map (viridis, cividis) for one-sided data and a diverging map only around a real zero. Otherwise: rainbow maps; false edges appear where hue jumps. Source: https://www.fabiocrameri.ch/colourmaps/
- Read a value back from a rendered frame and compare it with the data. Otherwise: a gamma or tone-mapping step shifts colours silently; the first take read back from the H.264 frame within the 2 percent limit.
- Render data frames with the Standard view transform, not Filmic or AgX. Otherwise: tone mapping bends the colour scale. Source: https://docs.blender.org/manual/en/latest/render/color_management.html
- In a line look (vector display, plotter, line art) judge the change with min_changed 0.01, not 0.05. Otherwise: a correct take fails; the cross-cell take, bars drawn as 1 px phosphor outlines growing from half to full height, changed 1.7 % of pixels with every value right.
- A dataset take whose bars grew from half height moved 2.4 % of the frame and stalled under the 0.05 change check: grow from zero or step the time axis, and keep any colour field off the data.
- Read the dataset with `data.read` and draw from its arrays, never from a reader written in the take. Otherwise: a packed NetCDF drawn raw shows 0 to 3,000 for a field of 273 to 303 kelvin, and the fill value -32767 becomes the deepest colour.
- Give DICOM voxels their spacing from `geometry.spacing_mm`. Otherwise: a 2.5 mm slice series drawn with 0.5 mm pixels is squashed five times along z.
- Order slices by position along the slice normal, not by file name. Otherwise: a series exported as IM10, IM2, IM3 is shuffled; the contract test writes the slices out of order and expects them back in place.
- Give PyVista a fixed clim and read actor.mapper.scalar_range back. Otherwise: each frame scales its colour bar to its own data and a series cannot be compared.
- Use a CMasher or viridis-family colour map and check its lightness rises end to end. Otherwise: jet or rainbow, whose lightness does not rise monotonically, invents edges in smooth data. (Source: CMasher's README, 14 Dec 2026; not yet run here.)
