# Rubicon Ridge, working model v5.3: IN DEVELOPMENT (Dec. 2, 2026)

**Development version. Not a finding and not for citation.** The design is reduced, and the spotting is a deterministic upper bound, not a probability model. v5 and v5.2 are also unpublished; the version number follows the working series.

v5.3 takes v5.2 and adds the two ways the fire could have reached the ranges earlier than any v5.2 run (no v5.2 run reaches them before about 3:31 p.m.):

1. **Embers thrown ahead of the fire (spotting).** Each cell that burns after the cold front throws embers 250, 500 or 1,000 m downwind, straight ahead and 15 degrees either side. A spot fire starts 1 or 2 minutes after the embers land. The embers travel at the wind speed. Every qualifying cell spots, so this is the most the fire could gain from spotting at that distance and delay.
2. **A westerly ahead of the front.** v5 fits the cold front to nine stations and sensors, and has it reach the fire at about 3:28. But the airfield station (CZWN), 15 km west, recorded an 82 km/h gust from the west (269 degrees) at 3:16, before its wind veered to the north-west. Schedules W8 and W9 test what happens if a 61 km/h westerly reached the fire 12 minutes ahead of the fitted front, then hand over to the observed wind (W1) or to 315 degrees (W4). This deliberately contradicts the fitted front timing.

Everything else is v5.2: the grid, the four pre-front cases, the three front times, both fuels, both fire shapes, the spring-burn factors, the burn scar used for fitting, and the weighting. With spotting off, v5.3 reproduces v5.2 exactly (checked on 72 runs). Scripts are in `scripts/rubicon_ridge/model_v5_3/`.

## In plain English

- **Embers bring the fire to the ranges about 3 to 10 minutes sooner and still fit the burn scar almost as well.** Best fit 0.48-0.515, against 0.536 without spotting. Range 15 is reached at about **3:34** (3:30-3:38) across the spotting runs, against 3:41 (3:34-3:57) without. No spotting run reaches Range 15 by 3:28. The earliest is about 3:29, with 1 km jumps landing a minute later.
- **A westerly ahead of the front, without spotting, is the only way any run gets fire to Range 15 by 3:28.** It does so in 17% of those runs' weight. Their middle time is 3:39, with a range of 3:26 to 3:49. They fit the scar worse (0.494) because a westerly pushes the fire east, past the ranges, as well as onto them. They also need GOES-18's zero reading at 3:20 to be wrong: those runs have the fire putting out about 1,800 MW at 3:20. GOES did read through cloud flagged 96-100%, so that is possible but a stretch.
- **A westerly ahead of the front plus embers is ruled out by the scar.** Best fit 0.31-0.40: the fire burns too much ground that did not burn.
- **Every v5.3 setting moves the fire further from DND's "just before 4:00."** With spotting, all of the weight at Range 15 arrives before 3:45. Without it, 65% does.

## Arrival (clock MDT, Oct. 17; scar-limited runs; weighted median, 10-90% within each group)

| Group | Runs | Best fit (J) | Range 2 | Range 15 | Road head | Range 15 by 3:28 |
|---|---|---|---|---|---|---|
| Baseline (no spotting, W1/W4) | 576 | 0.536 | 15:38 (15:33-15:50) | 15:41 (15:34-15:57) | 15:40 (15:34-15:55) | 0% |
| Spotting, W1/W4 | 3,456 | 0.515 | 15:34 (15:30-15:37) | 15:34 (15:30-15:38) | 15:34 (15:30-15:38) | 0% |
| Westerly ahead, no spotting | 576 | 0.494 | | 15:39 (15:26-15:49) | | 17% |
| Westerly ahead plus spotting | 3,456 | 0.31-0.40 | about 15:17-15:28 | about 15:19-15:26 | | ruled out by fit |

**Range 15 by spotting setting (W1/W4):**

| Ember distance / delay | none | 250 m / 2 min | 250 m / 1 min | 500 m / 2 min | 500 m / 1 min | 1,000 m / 2 min | 1,000 m / 1 min |
|---|---|---|---|---|---|---|---|
| Median arrival | 15:41 | 15:38 | 15:35 | 15:34 | 15:32 | 15:33 | 15:31 |
| Best fit (J) | 0.536 | 0.513 | 0.495 | 0.483 | 0.500 | 0.515 | 0.512 |

The weight shares in `arrival_summary.json` pooled across groups depend on how many runs each group has, which is a design choice. Read results within groups.

## Files

- `config.json`: the design.
- `ensemble_runs.csv`: one row per run: settings, fit, spread rates, arrival at each reference point, distance from the fire to each point at 3:28, indicative GOES-18 fire power, and burned area at 3:20-4:00.
- `arrival_summary.json`: summaries by group and spotting setting, the 3:20 GOES check, and the 15 best-fitting runs.
- `fig_v53_spotting_westerly.png`: arrival at Range 15 and best fit, by setting.

## Limits

- **Development version.** The design is reduced: spread multipliers 0.5, 1.0 and 1.5, and wind schedules W1, W4, W8 and W9 only.
- **Spotting is deterministic.** Every cell spots, so it gives the most the fire could gain. Real spotting is patchy and probabilistic. A probabilistic version is the next step.
- **The westerly lead is one value.** It assumes 12 minutes, 61 km/h and 270 degrees at the fire, against the fitted front. No station records it at the fire.
- **The burn scar cannot settle speed.** The GOES-18 readings after 3:20 were taken through cloud.
- As in v5 and v5.2: 40 m grid, and points 10-20 m outside the mapped edge sit on it.
