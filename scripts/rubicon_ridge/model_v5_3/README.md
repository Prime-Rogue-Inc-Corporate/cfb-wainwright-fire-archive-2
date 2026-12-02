# Rubicon Ridge v5.3 scripts (in development)

v5.2 plus two things: ember spotting ahead of the fire, and a westerly reaching the fire 12 minutes ahead of the fitted cold front. Development version: the design is reduced, and the spotting is a deterministic upper bound, not a probability model.

Run from this folder, after v5's inputs exist (`../model_v5/`, `data/rubicon-ridge/model_v5/prefront/`) and with part 1 of the archive checked out next to this repository (or `CFB_ARCHIVE_1` set).

1. `python3 v53_ensemble.py` (optionally `--cases a,b` to split across processes): 8,064 runs. Checkpoints go in `_v5_scratch/grids_v53/` (rows only; no grids are kept).
2. `python3 v53_fit.py`: weights, summaries and the figure, in `data/rubicon-ridge/model_v5_3/`.

- `v53_inputs.py`: v5.2's schedules plus W8 and W9, which add the westerly lead.
- `v53_common.py`: `spread_v53()`, which is v5's engine plus spotting. With a spot distance of 0 it gives v5.2's results exactly; this was checked on 72 runs.
