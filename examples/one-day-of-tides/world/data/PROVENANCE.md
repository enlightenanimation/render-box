# Where the data comes from

`water_level.csv` was fetched once from the NOAA CO-OPS data API and is kept exactly as it arrived. Nothing reads the
network at render time: `world/bake.py` reads this file once and writes the day into `bake.json`, which the pictures
and the sound read.

| | |
| --- | --- |
| Station | 9414290, San Francisco, CA (NOAA National Ocean Service, Center for Operational Oceanographic Products and Services) |
| Day | 2026-11-24, 00:00 to 23:54, one reading every 6 minutes (240 readings) |
| Datum | MLLW (mean lower low water): every height is metres above it |
| Units | metric (metres) |
| Time zone | `lst_ldt`, the station's local time. On 24 November that is Pacific Standard Time, PST, UTC−8 (daylight time had ended) |
| Retrieved | 2026-11-26T18:51:14Z (UTC), with `curl` |

## The request

Observed water level (`water_level`):

```
https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=water_level&application=render_engine_tutorial&begin_date=20261124&end_date=20261124&datum=MLLW&station=9414290&time_zone=lst_ldt&units=metric&interval=6&format=csv
```

`application` is a free-text label NOAA asks callers to send. The `water_level` product is six-minute data.

## The file

| File | Bytes | SHA-256 | Columns |
| --- | --- | --- | --- |
| `water_level.csv` | 9399 | `7111b2bca1a58b6156e67bbd3d7b5530bb65317924040097e3c448f5a40048c3` | `Date Time, Water Level, Sigma, O or I (for verified), F, R, L, Quality` |

Check it with `shasum -a 256 world/data/water_level.csv` (or `sha256sum`).

Every row has quality flag `p`: **preliminary** data, which NOAA had not yet verified when it was retrieved. NOAA
may revise preliminary values later, so the same request made another day can answer different numbers. That is
why the file is pinned here and not fetched again.

The highest reading of the day is 2.509 m at 10:06 and the lowest −0.056 m at 17:24. Between readings the film joins
them with straight lines.

## What the film adds, and what it does not change

The tutorial's one edit (`ships` in `params.json`) never touches these readings. The ship's wake is the film's own
model, added on top of the water level in `bake.py`; it is not in NOAA's data and nothing in the data says a ship
passed. The data are never changed: if you try the README's suggestion of raising a reading, do it in a copy and
know that the result is no longer NOAA's.

## Rights and citation

These data were produced by NOAA's National Ocean Service (NOS), an agency of the United States Government, and are
in the public domain in the United States (17 U.S.C. § 105). NOAA's CO-OPS disclaimer
(https://tidesandcurrents.noaa.gov/disclaimers.html, read 2026-11-26) says, under "Use of Data and Products":

> The information on government servers are in the public domain, unless specifically annotated otherwise, and may
> be used freely by the public. [...] This information shall not be modified in content and then presented as
> official government material. [...] NOS requests that attribution be given whenever NOS material is reproduced
> and re-disseminated.

So the tutorial credits the source and never presents its own wake or edits as NOAA's. The attribution it uses:

> NOAA/NOS/CO-OPS. Water levels, station 9414290, San Francisco, CA, 24 November 2026. Center for Operational
> Oceanographic Products and Services, National Ocean Service, National Oceanic and Atmospheric Administration.
> Retrieved 26 November 2026 from https://tidesandcurrents.noaa.gov/.

NOAA does not endorse this tutorial.
