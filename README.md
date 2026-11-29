# Cliff-jump terrain classifier

A small neural network that reads physical facts about a point on a US shoreline and estimates whether the terrain looks like a cliff-jumping spot. Built on data from CliffScout, a catalog of jumping spots.

**Result on four held-out states (Tennessee, Oregon, New York, Utah):**

| Model | Recall | Precision | AUC |
|---|---|---|---|
| Neural network (21 → 16 → 8 → 1, 497 weights) | 0.907 | 0.803 | 0.961 |
| Logistic regression baseline | 0.898 | 0.770 | 0.967 |

The two are close to a tie: the signal is strong and mostly simple. **Read the full write-up:** https://gatorgroves69.github.io/cliff-jump-network/

In a check of the five highest-scoring unrecorded points, one turned out to be a real cliff-jumping quarry that was not in the catalog.

## What is here

| File | What it is |
|---|---|
| `docs/index.html` | The write-up: question, data collection, checks, cleaning, network, results, limits |
| `cliff_jump_network.ipynb` | The Colab notebook: loads the data, builds and trains the network, tests it once |
| `data/model_ready.csv` | The training table: 3,735 rows, 21 inputs, label, state and split |
| `data/model_table.csv` | The same rows before one-hot encoding and scaling |
| `data/scaling.json` | Training-set averages and spreads used for scaling, and the state split |
| `prep_steps_2_3.py` | Turns `model_table.csv` into `model_ready.csv` |
| `CODEX_PROMPT.md` | The brief given to the coding agent that collected the measurements |

## Data

- 735 "yes" rows: natural-terrain jump spots from the CliffScout catalog.
- 3,000 "no" rows: random shoreline points within 15 km of a town and at least 1 km from every known spot. A "no" means no spot on record, not a confirmed bad location.
- Measurements come from public datasets: USGS 3DEP elevation, USGS 3D Hydrography, the State Geologic Map Compilation, NLCD tree canopy and PAD-US.

Exact coordinates are deliberately left out of this repository.

## Run it

Open the notebook in Google Colab, upload `data/model_ready.csv`, and choose Runtime → Run all.

The output describes terrain only. It says nothing about water depth, hazards, or whether jumping is allowed.
