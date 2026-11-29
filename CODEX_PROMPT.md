# Task: build one training table for a "can you cliff-jump here?" classifier

I am building a small neural network that takes physical facts about a point on a US shoreline and predicts whether it is a cliff-jumping spot. This task is DATA COLLECTION ONLY. Do not design, train or evaluate any model. The deliverable is one CSV, a data dictionary, and a hand-check sample.

## What I am giving you

`us_spots_yes.csv` (in this folder): 851 known US jumping spots from my own catalog. Columns: id, name, latitude, longitude, state, town, tier, pin_quality, jumping_banned, heights_ft, structure_hint.

- These coordinates are private. Never upload this file or any exact coordinate to an outside service beyond the minimum needed to query a public dataset, never commit it to git, and never print long lists of coordinates in your output.
- `structure_hint` is a rough keyword match on the name (bridge, pier, dock, platform, tower, diving board, water park, dam, rope swing...). It is a starting point, not a verdict.

## Rows

One row = one point on a shoreline. Every input is measured in a small radius around that point, with the IDENTICAL method for "yes" and "no" rows.

**Yes rows (target about 700 to 750).** Start from `us_spots_yes.csv` and keep natural-terrain jumps: cliffs, rock ledges, quarry walls, waterfalls. Also keep rope swings. Drop built structures: bridges, trestles, piers, docks, wharves, diving towers and boards, platforms, water parks, constructed pools. Use `structure_hint` plus the name to decide; when unsure, keep the row and set `review_flag = 1`. Banned spots stay in (the terrain is still jumpable). Keep rows with approximate pins but carry `pin_quality` through. Before measuring, snap each point to the nearest water edge in the hydrography data and record the snap distance; if the nearest water is more than 300 m away, keep the row but set `review_flag = 1`.

**No rows (target 3,000).** Random points on the shorelines or banks of US water bodies and rivers that meet ALL of these:
- within 15 km of a town or city (a US Census "place"), so the absence of a known spot means something;
- at least 1 km from every point in `us_spots_yes.csv` (all 851, including the ones dropped as structures);
- at most 3 points per water body, at least 500 m apart;
- spread across states in roughly the same proportions as the yes rows (same 44 states; allocate no rows per state proportional to that state's yes count, minimum 20 per state);
- a mix of water types rather than all lakes: aim for a spread across lake/pond, reservoir, river/stream, quarry or pit, and ocean/estuary shoreline;
- use a fixed random seed and record it.

## Columns (exactly these, in this order)

| Column | Meaning | Notes |
|---|---|---|
| id | catalog id for yes rows; `no_000001`... for no rows | helper |
| latitude, longitude | the snapped shoreline point | helper |
| label | 1 = known jump spot, 0 = sampled no | answer |
| state | US state name | helper (used later for the test split) |
| dist_town_km | distance to the nearest Census place boundary | helper |
| shore_drop_m | largest elevation drop from land to the water surface within 30 m of the water's edge, looking at land within 100 m of the point | input |
| ruggedness_1km | terrain ruggedness within 1 km: standard deviation of elevation in metres | input |
| water_type | one of: lake_pond, reservoir, river_stream, quarry_pit, ocean_estuary, other | input |
| water_size | surface area in hectares for standing water; channel width in metres for rivers | input; also give `water_size_unit` |
| rock_type | dominant mapped rock at the point, grouped into about 8 to 10 classes (granite and other intrusive, basalt and other volcanic, sandstone, limestone and dolomite, shale and mudstone, metamorphic, unconsolidated sediment, other, unknown) | input; also keep the source's raw unit name in `rock_type_raw` |
| dammed | 1 if the water body is impounded by a dam in the national dam inventory, else 0 | input |
| dam_height_m | height of that dam; blank if not dammed or not recorded | input |
| waterfall_100m | 1 if a mapped waterfall lies within 100 m, else 0 | input |
| tree_cover_pct | mean tree canopy percent within 100 m of the point | input |
| public_land | 1 if the point is on public or protected land, 0 if not | input; also give `land_manager` (e.g. USFS, NPS, state park, city) where known |
| pin_quality | from my file for yes rows; `sampled` for no rows | helper |
| snap_dist_m | how far the point was moved to reach the water edge | helper |
| review_flag | 1 if anything about the row is doubtful | helper |

## Sources

Use real public datasets and name the exact dataset and version behind every column. I believe the standard ones are below, but CONFIRM each is still the current source and say so if something has replaced it:

- Elevation (shore_drop_m, ruggedness_1km): USGS 3DEP, the 1/3 arc-second (about 10 m) seamless DEM. Use the 10 m grid everywhere; do not mix in finer lidar for some rows and not others.
- Water bodies, rivers, shorelines, water_type, water_size: the USGS National Hydrography Dataset (NHD / NHDPlus High Resolution) or its successor (3D Hydrography Program). OpenStreetMap `landuse=quarry` / flooded-quarry tags may be used to identify quarry_pit.
- rock_type: USGS State Geologic Map Compilation (SGMC).
- dammed, dam_height_m: US Army Corps National Inventory of Dams (NID).
- waterfall_100m: OpenStreetMap `waterway=waterfall` and USGS GNIS "Falls" features.
- tree_cover_pct: NLCD Tree Canopy Cover (USFS/MRLC), most recent year.
- public_land, land_manager: USGS PAD-US.
- dist_town_km: US Census TIGER/Line "Place" boundaries.
- Ocean shoreline, if NHD does not cover it: NOAA shoreline data.

## Rules that matter more than speed

1. Never invent or estimate a value. If a source has no value for a row, leave the cell blank. A blank is correct; a plausible guess ruins the dataset.
2. Compute every input from the datasets by code, not from memory or from a web search about the place. Do not use the spot's name or description to fill in any input.
3. Same code path for yes and no rows. Nothing about how a row was measured may reveal its label.
4. Hawaii and Alaska: include them only if every source above covers them; otherwise drop those rows and tell me how many.
5. If a download is too large or an API rate-limits you, say so and propose the smallest change (e.g. tile-by-tile downloads, or a public cloud-hosted copy of the same dataset). Do not silently switch to a different dataset or a smaller sample.
6. Keep all code in this folder as runnable scripts, with a fixed random seed, so the table can be rebuilt.

## Deliverables (all in this folder)

1. `training_table.csv`: the table above.
2. `DATA_DICTIONARY.md`: for every column, the dataset name, version or date, download URL, the exact calculation, and the percentage of rows left blank (reported separately for yes and no rows).
3. `handcheck_sample.csv`: 20 randomly chosen rows (10 yes, 10 no) with a map link for each, so I can check by eye that the steepness, water type and land ownership look right.
4. `BUILD_REPORT.md`: how many yes rows were dropped as structures and why (list the names), how many rows have `review_flag = 1`, the per-state counts of yes and no rows, the random seed, and anything that did not go to plan.
5. A summary table in your final message: row counts by label, and for each input the mean (or class counts) for yes rows versus no rows.

## Order of work

Do a small end-to-end pass first: 20 yes rows and 20 no rows from two states, all columns filled. Show me that mini-table and the blank rates before running the full build. Then run the full build.
