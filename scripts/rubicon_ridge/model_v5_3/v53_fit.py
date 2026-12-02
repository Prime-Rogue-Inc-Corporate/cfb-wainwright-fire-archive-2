"""Rubicon Ridge v5.3 (IN DEVELOPMENT), step 2: weights and summaries.
Usage: python3 -I v53_fit.py
Reads the checkpoints written by v53_ensemble.py (scratch grids_v53/rows_*.csv).

Weights: as v5 and v5.2, w = exp((J - J_max) / 0.05) over all runs (all use spring-burn factor 0.5 or 0.75).
Groups reported separately:
  baseline   no spotting, no westerly lead (W1/W4): the v5.2 engine on v5.3's reduced design
  spotting   spot distance 250 / 500 / 1,000 m, delay 1 or 2 min, W1/W4
  westerly   W8/W9 (westerly 12 min ahead of the front), with and without spotting
Also: share of weight with fire at each point by 15:28 / 15:33 / 15:37 / 15:39, distance from the fire to each point at 15:28,
and the indicative GOES-18 15:20 check (GOES read 0 MW at 15:20 through cloud flagged 96-100%).
Outputs (data/rubicon-ridge/model_v5_3/): arrival_summary.json, ensemble_runs.csv, fig_v53_spotting_westerly.png.
Private extra points: if V53_EXTRA_POINTS is set, their summary is written next to that file only.
"""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../model_v5"))
import numpy as np, pandas as pd
import v5_common as C

OUT = os.path.join(C.REPO, "data/rubicon-ridge/model_v5_3"); GRIDS = os.path.join(C.SCRATCH, "grids_v53")
df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(GRIDS, "rows_*.csv")))], ignore_index=True)
cfg = json.load(open(os.path.join(OUT, "config.json")))
full = 4 * 3 * 4 * 2 * 3 * 2 * 2 * 7
print("runs", len(df), "of", full)
mx = df.jaccard.max()
df["weight"] = np.exp((df.jaccard - mx) / 0.05); df["weight"] /= df.weight.sum()
df["group"] = np.where(df.westerly_lead_min > 0, "westerly", np.where(df.spot_d > 0, "spotting", "baseline"))
df["spot"] = df.spot_d.astype(int).astype(str) + "m/" + df.spot_delay.map(lambda x: f"{x:g}") + "min"
df.loc[df.spot_d == 0, "spot"] = "none"
fast = df.head_ros_kmh_mean_0_30 >= 11

PTS = ["Range 2 (RSO)", "Range 15 (RSO)", "Road head"]
TIMES = {"by_1528": 28, "by_1530": 30, "by_1535": 35, "by_1545": 45, "by_1600": 60}      # public outputs
TIMES_PRIV = {f"by_15{int(t):02d}": int(t) for t in os.environ.get("V53_PRIV_TIMES", "28,30,35,45").split(",")}   # private summary only (times set outside the repo)
def stats(x, w):
    x = np.asarray(x, float); w = np.asarray(w, float)
    if w.sum() <= 0 or not np.isfinite(x).any(): return None
    q = {k: C.wquant(x, w, p) for k, p in (("p10", .1), ("median", .5), ("p90", .9))}
    return {k: C.hm(v) for k, v in q.items()} | {"median_min": round(q["median"], 1)}
def block(x, d28, sub, times=None):
    times = times or TIMES
    w = df.weight * sub
    o = {"all": stats(x, w), "runs_ge_11kmh": stats(x, w * fast), "earliest_run": C.hm(float(np.nanmin(x[sub]))) if sub.any() else None}
    tw = w.sum()
    for k, t in times.items(): o[f"share_{k}"] = round(float(w[x <= t].sum() / tw), 3) if tw > 0 else None
    if d28 is not None: o["dist_m_at_1528"] = {k: round(C.wquant(d28, w, p)) for k, p in (("p10", .1), ("median", .5), ("p90", .9))}
    return o
summ = dict(model="Rubicon Ridge, working model v5.3 (IN DEVELOPMENT)", runs=len(df), complete=len(df) == full, J_max=round(float(mx), 4),
            weighting="w = exp((J - J_max)/0.05), all runs", groups={}, by_spot={}, by_schedule={}, points={}, goes_1520={}, best_runs=None)
for g in ("baseline", "spotting", "westerly"):
    s = df.group == g
    summ["groups"][g] = dict(runs=int(s.sum()), weight=round(float(df.weight[s].sum()), 4), J_max=round(float(df.jaccard[s].max()), 4))
for k, s in df.groupby("spot"):
    summ["by_spot"][k] = dict(J_max=round(float(s.jaccard.max()), 4), weight=round(float(s.weight.sum()), 4))
for k, s in df.groupby("schedule"):
    summ["by_schedule"][k] = dict(J_max=round(float(s.jaccard.max()), 4), weight=round(float(s.weight.sum()), 4))
for p in PTS:
    x = df[f"arr_scar|{p}"].values; d28 = df[f"dist_m_1528|{p}"].values
    summ["points"][p] = {"all_runs": block(x, d28, np.ones(len(df), bool)),
                         **{g: block(x, d28, (df.group == g).values) for g in ("baseline", "spotting", "westerly")},
                         "by_spot_W1W4": {k: block(x, d28, ((df.spot == k) & (df.group != "westerly")).values) for k in sorted(df.spot.unique())}}
for g in ("baseline", "spotting", "westerly"):
    s = df.group == g
    summ["goes_1520"][g] = {"model_mw_median_weighted": round(C.wquant(df["frp_model_mw_15:20"][s], df.weight[s], .5)), "observed_mw": 0.0,
                            "note": "GOES-18 read 0 MW at 15:20 through cloud flagged 96-100%; indicative only"}
best = df.sort_values("jaccard", ascending=False).head(15)
summ["best_runs"] = best[["run", "jaccard", "group", "spot", "head_ros_kmh_mean_0_30", "stop_time"] + [f"arr_scar|{p}" for p in PTS]].to_dict("records")
json.dump(summ, open(os.path.join(OUT, "arrival_summary.json"), "w"), indent=1, default=float)
df.drop(columns=[c for c in df.columns if c.startswith("arr_free|")]).to_csv(os.path.join(OUT, "ensemble_runs.csv"), index=False)

XP = os.environ.get("V53_EXTRA_POINTS")
if XP:
    xa = json.load(open(os.path.join(os.path.dirname(XP), "v53_extra_point_arrivals.json")))
    names = sorted({k.split("|")[-1] for k in xa if not k.endswith("|d1528")})
    priv = {}
    for nm in names:
        x = df.run.map(lambda r: xa.get(f"{r}|{nm}", np.nan)).values.astype(float)
        d = df.run.map(lambda r: xa.get(f"{r}|{nm}|d1528", np.nan)).values.astype(float)
        priv[nm] = {"all_runs": block(x, d, np.ones(len(df), bool), TIMES_PRIV), **{g: block(x, d, (df.group == g).values, TIMES_PRIV) for g in ("baseline", "spotting", "westerly")},
                    "by_spot_W1W4": {k: block(x, d, ((df.spot == k) & (df.group != "westerly")).values, TIMES_PRIV) for k in sorted(df.spot.unique())}}
    json.dump(priv, open(os.path.join(os.path.dirname(XP), "v53_private_points_summary.json"), "w"), indent=1, default=float)

# figure: Range 15 arrival by spotting setting and the westerly lead; fit on the right
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
order = ["none", "250m/2min", "250m/1min", "500m/2min", "500m/1min", "1000m/2min", "1000m/1min"]
fig, (ax, bx) = plt.subplots(1, 2, figsize=(9.5, 4.6), gridspec_kw=dict(width_ratios=[3, 1.1]), sharey=True)
ylab = []
for gi, grp in enumerate(("W1/W4", "westerly")):
    for si, sp in enumerate(order):
        sub = (df.spot == sp) & ((df.group != "westerly") if grp == "W1/W4" else (df.group == "westerly"))
        y = gi * (len(order) + 1) + si
        st = stats(df["arr_scar|Range 15 (RSO)"][sub], df.weight[sub]) if df.weight[sub].sum() > 0 else None
        if st is None: continue
        tm = lambda s: int(s.split(":")[0]) * 60 + int(s.split(":")[1]) - 900
        col = "#888" if sp == "none" else "#b5412b"
        if grp == "westerly": col = "#2b5fb5"
        ax.plot([tm(st["p10"]), tm(st["p90"])], [y, y], color=col, lw=3); ax.plot(tm(st["median"]), y, "o", color="k", ms=4)
        bx.barh(y, df.jaccard[sub].max(), color=col, height=0.6)
        ylab.append((y, ("" if grp == "W1/W4" else "westerly ahead, ") + ("no spotting" if sp == "none" else "embers " + sp)))
ax.set_yticks([a for a, _ in ylab]); ax.set_yticklabels([b for _, b in ylab], fontsize=8)
ax.axvline(27.9, color="#555", ls=":", lw=1); ax.text(28.2, -0.9, "front reaches the fire ~3:28", fontsize=7.5)
ax.axvspan(45, 60, color="#2b5fb5", alpha=0.07); ax.text(52.5, -0.9, 'DND: "just before 4:00"', fontsize=7.5, ha="center", color="#2b5fb5")
ax.set_xlim(15, 65); ax.invert_yaxis(); ax.set_xticks(range(15, 66, 5)); ax.set_xticklabels([f"3:{m:02d}" if m < 60 else f"4:{m - 60:02d}" for m in range(15, 66, 5)], fontsize=8)
ax.set_xlabel("fire at Range 15 (official grid), p.m. MDT: weighted median and 10-90% within each group", fontsize=8.5)
bx.set_xlim(0.2, 0.56); bx.set_xlabel("best fit to the scar (J)", fontsize=8.5); bx.axvline(mx, color="#555", ls=":", lw=1)
fig.suptitle("v5.3 (in development): embers ahead of the fire, and a westerly ahead of the front", fontsize=10)
plt.tight_layout(); plt.savefig(os.path.join(OUT, "fig_v53_spotting_westerly.png"), dpi=150)
print(json.dumps(summ["groups"], indent=1)); print(json.dumps(summ["by_spot"]))
for p in PTS: print(p, json.dumps({g: summ["points"][p][g] for g in ("all_runs", "baseline", "spotting", "westerly")}))
