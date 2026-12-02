# Rubicon Ridge v5.2 scripts

Run from this folder, after v5's inputs exist (`../model_v5/`, `data/rubicon-ridge/model_v5/prefront/`) and with part 1 of the archive checked out next to this repository (or `CFB_ARCHIVE_1` set).

1. `python3 v52_ensemble.py` (optionally `--cases a,b` to split across processes): 3,360 runs, checkpoints in `_v5_scratch/grids_v52/`.
2. `python3 v52_fit.py`: weights, summaries and the figure in `data/rubicon-ridge/model_v5_2/`.

`v52_inputs.py` builds v5's five wind schedules from `../model_v5/v5_inputs.py` (unchanged, outputs redirected to scratch) and adds the two gust-surge schedules. If `data/rubicon-ridge/raw/eccc_swob/swob_hourly_key_vars.csv` is missing here, it reads part 1's copy.
