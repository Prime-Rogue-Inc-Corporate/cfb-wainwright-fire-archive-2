# Rubicon Ridge, working model v5.2 (Dec. 2, 2026)

This is v5 (`../model_v5/`) re-run with two additions, to test whether the fire could have reached the ranges earlier than v5's middle estimate. Everything else is unchanged: the grid, the pre-front fire, the moving cold front (at the fire about 3:28 p.m., fitted to nine stations and sensors), the burn scar used for fitting and the weighting. Scripts are in `scripts/rubicon_ridge/model_v5_2/`. A working model, not a final finding. v5 is unpublished; the version number follows the working series.

## In plain English

- **A faster fire fits the burn scar just as well.** v5.2 adds spread rates 1.5 and 1.75 times the Canadian grass model's rate (about 10-18 km/h at the head). Their best fit to the scar (0.536) equals the slower runs'. The scar's shape cannot tell a fast fire from a slow one, as in v5.
- **The satellite record leans fast, weakly.** GOES-18 read the fire at 1,215 MW at 3:30 p.m., 336 MW at 3:40 and nothing at 3:50, all through cloud. No run reproduces a drop that steep: in every run the fire is still burning at 3:50 at roughly half to two-thirds of its 3:30 power, fast or slow (medians 0.6 of the 3:30 value at both 3:40 and 3:50). Weighting runs by how close they come (a sensitivity) moves weight toward the fastest runs (31% on 1.75x against 6% on 0.5x), but the main message is that the satellite's 3:40-3:50 readings are probably cut by cloud and smoke, so they cannot settle the speed.
- **Arrival times.** Weighted by fit to the scar: Range 2 about **3:37** (3:33-3:50), Range 15 about **3:40** (3:35-3:57), the road head about **3:39** (3:34-3:55). On runs at or above 11 km/h, near an independent expert's expected rate of about 12.7 km/h: Range 15 about **3:37** (3:33-3:42), the road head about **3:36** (3:33-3:41). The fastest well-fitting run reaches Range 15 at about 3:33.
- **The gust surge does not help.** Two new wind schedules gave 72 km/h from the west (275-290 deg) for the first 15 minutes after the front, from the 82 km/h westerly gust the airfield station recorded as the front passed. They fit the scar worse (best 0.48 and 0.51, against 0.536) and bring the fire to the ranges later, because a westerly pushes the fire east, past the ranges, rather than south-east onto them. The scar again favours north-westerly winds (315 deg).
- **No run reaches the ranges before about 3:31.** At 3:28, when the front reaches the fire, the model fire is still about a kilometre west-north-west of the road head.

## Arrival (clock MDT, Oct. 17; scar-limited runs, cell containing each point)

| Point | v5 (weighted) | v5.2 (weighted by scar) | v5.2, scar x GOES decline | v5.2, runs ≥ 11 km/h |
|---|---|---|---|---|
| Range 2 (official grid) | 15:39 (15:34-15:51) | 15:37 (15:33-15:50) | 15:39 (15:31-15:44) | 15:35 (15:32-15:39) |
| Range 15 (official grid) | 15:42 (15:36-15:58) | 15:40 (15:35-15:57) | 15:41 (15:31-15:47) | 15:37 (15:33-15:42) |
| Road head | 15:42 (15:36-15:56) | 15:39 (15:34-15:55) | 15:41 (15:31-15:46) | 15:36 (15:33-15:41) |
| Range 2 point (OSM, v4) | 15:36 (15:32-15:43) | 15:34 (15:31-15:43) | 15:36 (15:29-15:39) | |

**By spread rate (weighted medians, 10-90%)**

| Multiplier | Head spread, first 30 min | Range 2 | Range 15 | Road head |
|---|---|---|---|---|
| 0.5 | 3.5-5.2 km/h | 15:49 | 15:55 (15:47-16:07) | 15:54 |
| 1.0 | 7.0-10.4 km/h | 15:39 | 15:42 (15:37-15:49) | 15:41 |
| 1.25 | 8.8-13.0 km/h | 15:37 | 15:39 (15:35-15:45) | 15:38 |
| 1.5 (new) | 10.5-15.6 km/h | 15:35 | 15:37 (15:34-15:43) | 15:37 |
| 1.75 (new) | 12.3-18.2 km/h | 15:34 | 15:36 (15:33-15:40) | 15:35 |

Without the two gust-surge schedules, the scar-weighted medians are Range 2 15:37, Range 15 15:39, road head 15:38.

## What changed from v5

| | v5 | v5.2 |
|---|---|---|
| Spread multipliers on FBP grass | 0.5 / 1.0 / 1.25 | **0.5 / 1.0 / 1.25 / 1.5 / 1.75** |
| Wind schedules | W1-W5 (sustained wind only) | W1-W5 plus **W6** (gust surge, then CZWN observed) and **W7** (gust surge, then 315 deg) |
| Spring-burn factors | 0.5, 0.75 weighted; 1.0 unweighted control | 0.5, 0.75 (control dropped) |
| Runs | 2,160 | **3,360** |
| GOES-18 | absolute-power weighting as a sensitivity | **dropped**: GOES-18's cloud mask flagged 96-100% cloud over the burn all afternoon, and its smoke and dust classifier could not see through it. Replaced by a **decline** sensitivity on ratios to 3:30, which cancel an attenuation common to the three scans |

Why 1.5 and 1.75: the FBP grass rate levels off above about 40 km/h of wind, and the post-front wind was about 48-61 km/h sustained with gusts to 82. The expert's expected rate (about 12.7 km/h) sits at the top of v5's range; v5.2 brackets it. Grassland fire models built for strong winds (e.g. CSIRO, Cheney, Gould & Catchpole 1998) allow faster spread than FBP at these speeds. The multipliers are a sensitivity range, not a fitted value.

## Files

- `config.json`: the design.
- `ensemble_runs.csv`: one row per run: factors, fit (Jaccard), implied spread rates, arrival at each reference point, modelled GOES-18 fire power at 15:10-15:50, burned area by 15:31, 15:41, 15:51 and 16:00, and the decline ratios.
- `arrival_summary.json`: weighted summaries (scar; scar x decline), by factor, the v5 comparison and the ten best runs.
- `fig_v5_vs_v52.png`: arrival at Range 2, Range 15 and the road head, v5 against v5.2.

## Limits

- The burn scar cannot constrain spread speed. The GOES decline term is the only speed constraint here, and it rests on readings through cloud.
- Pre-front fire as v5 (four cases bracketing the noon and 2:49 p.m. detections). No run moves the fire closer to the ranges before the front.
- No spotting (embers carried ahead of the front) is modelled. Spotting would make the fire arrive earlier than any run here.
- 40 m grid; points 10-20 m outside the mapped edge sit on it.
