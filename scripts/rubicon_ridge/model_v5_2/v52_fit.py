"""Rubicon Ridge v5.2, step 2: weights and arrival-time summaries.
Usage: python3 -I v52_fit.py
Reads the checkpoints written by v52_ensemble.py (scratch grids_v52/rows_*.csv) and v5's arrival_summary.json for comparison.

Weights
  scar      as v5: each free run is stopped when its burned area equals the scar's; w = exp((J - J_max) / 0.05). All v5.2 runs
            use spring-burn factor 0.5 or 0.75, so all are weighted.
  decline   SENSITIVITY: scar weight x a GOES-18 term on the SHAPE of the fire-power record, not its size. GOES-18 read 1,215 MW at
            15:30, 336 MW at 15:40 and nothing at 15:50 (all through cloud flagged 96-100%; v5's absolute-FRP weighting is not used
            here because cloud and smoke attenuation of unknown size make absolute values unreliable). Ratios to 15:30 cancel a
            common attenuation: observed r40 = 0.28; r50 below detection (one pixel of 76.5 MW was detected at 15:10, so take
            r50 < about 0.06). Term = exp(-0.5 (ln((r40 + 0.05) / 0.33) / ln 2)^2) x exp(-0.5 (max(0, r50 - 0.06) / 0.1)^2).
            Indicative only: it assumes the cloud did not change much between scans.
Outputs (data/rubicon-ridge/model_v5_2/): arrival_summary.json, ensemble_runs.csv, fig_v5_vs_v52.png.
Private extra points: if V52_EXTRA_POINTS is set, their weighted arrival summary is written next to that file only.
"""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../model_v5"))
import numpy as np, pandas as pd
import v5_common as C

OUT52 = os.path.join(C.REPO, "data/rubicon-ridge/model_v5_2"); GRIDS = os.path.join(C.SCRATCH, "grids_v52")
SCALE = 0.05
df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(GRIDS, "rows_*.csv")))], ignore_index=True)
cfg = json.load(open(os.path.join(OUT52, "config.json")))
full = len(cfg["cases"]) * len(cfg["front_times_at_fire"]) * len(cfg["schedules"]) * len(cfg["fuels"]) * len(cfg["ros_multipliers"]) * 2 * 2
print("runs", len(df), "of", full)

mx = df.jaccard.max()
df["weight"] = np.exp((df.jaccard - mx) / SCALE); df["weight"] /= df.weight.sum()
m30 = np.maximum(df["frp_model_mw_15:30"], 1.0); r40 = df["frp_model_mw_15:40"] / m30; r50 = df["frp_model_mw_15:50"] / m30
df["r40"] = r40.round(3); df["r50"] = r50.round(3)
df["decline_term"] = np.exp(-0.5 * (np.log((r40 + 0.05) / 0.33) / np.log(2)) ** 2) * np.exp(-0.5 * (np.maximum(0, r50 - 0.06) / 0.1) ** 2)
df["weight_decline"] = df.weight * df.decline_term; df["weight_decline"] /= df.weight_decline.sum()

PTS = ["Range 2 (RSO)", "Range 15 (RSO)", "Road head", "Range 2 point (OSM, v4)"]
def stats(col, w, sub=None):
    d = df if sub is None else df[sub]
    x = d[col].values; ww = d[w].values
    if ww.sum() <= 0: return None
    q = {k: C.wquant(x, ww, p) for k, p in (("p10", .1), ("median", .5), ("p90", .9))}
    return {k: C.hm(v) for k, v in q.items()} | {"median_min": round(q["median"], 1)}
summ = dict(model="Rubicon Ridge, working model v5.2", runs=len(df), complete=len(df) == full, J_max=round(float(mx), 4),
            weighting={"scar": "w = exp((J - J_max)/0.05), all runs", "decline": "scar weight x GOES-18 15:40/15:30 and 15:50/15:30 ratio term (sensitivity)"},
            points={}, by_factor={}, implied_post_front_ros_kmh={}, v5_comparison={})
for p in PTS:
    summ["points"][p] = {w: stats(f"arr_scar|{p}", w) for w in ("weight", "weight_decline")}
    summ["points"][p]["by_ros_mult"] = {str(m): stats(f"arr_scar|{p}", "weight", df.ros_mult == m) for m in cfg["ros_multipliers"]}
    summ["points"][p]["by_schedule"] = {s: stats(f"arr_scar|{p}", "weight", df.schedule == s) for s in cfg["schedules"]}
    summ["points"][p]["runs_ros_ge_11kmh"] = stats(f"arr_scar|{p}", "weight", df.head_ros_kmh_mean_0_30 >= 11)
    summ["points"][p]["share_weight_before_1537"] = round(float(df.loc[df[f"arr_scar|{p}"] <= 37, "weight"].sum()), 3)
    summ["points"][p]["share_weight_decline_before_1537"] = round(float(df.loc[df[f"arr_scar|{p}"] <= 37, "weight_decline"].sum()), 3)
for f in ("case", "front", "schedule", "fuel", "ros_mult", "spring_factor", "shape"):
    summ["by_factor"][f] = {str(k): {"weight": round(float(v), 3), "weight_decline": round(float(df.loc[df[f] == k, "weight_decline"].sum()), 3),
                                     "J_max": round(float(df.loc[df[f] == k, "jaccard"].max()), 4)} for k, v in df.groupby(f).weight.sum().items()}
for w in ("weight", "weight_decline"):
    summ["implied_post_front_ros_kmh"][w] = {k: round(C.wquant(df.head_ros_kmh_mean_0_30, df[w], p), 2) for k, p in (("p10", .1), ("median", .5), ("p90", .9))}
summ["implied_post_front_ros_kmh"]["share_weight_ge_11"] = round(float(df.loc[df.head_ros_kmh_mean_0_30 >= 11, "weight"].sum()), 3)
summ["free_run_stop_time"] = {w: stats("stop_min", w) for w in ("weight", "weight_decline")}
v5 = json.load(open(os.path.join(C.OUT, "arrival_summary.json")))
for p in PTS:
    summ["v5_comparison"][p] = dict(v5=v5["points"][p]["scar_limited_cell_weighted"]["clock"], v5_goes=v5["points"][p]["scar_limited_cell_goes_weighted"]["clock"],
                                    v52=summ["points"][p]["weight"], v52_decline=summ["points"][p]["weight_decline"])
best = df.sort_values("jaccard", ascending=False).head(10)
summ["best_runs"] = best[["run", "jaccard", "head_ros_kmh_mean_0_30", "stop_time"] + [f"arr_scar|{p}" for p in PTS]].to_dict("records")
json.dump(summ, open(os.path.join(OUT52, "arrival_summary.json"), "w"), indent=1, default=float)
df.drop(columns=[c for c in df.columns if c.startswith("arr_free|")]).to_csv(os.path.join(OUT52, "ensemble_runs.csv"), index=False)

# private extra points (never written into the repo)
XP = os.environ.get("V52_EXTRA_POINTS")
if XP:
    xa = json.load(open(os.path.join(os.path.dirname(XP), "v52_extra_point_arrivals.json")))
    names = sorted({k.split("|")[-1] for k in xa})
    priv = {}
    for nm in names:
        df["_x"] = df.run.map(lambda r: xa.get(f"{r}|{nm}", np.nan))
        priv[nm] = {w: stats("_x", w) for w in ("weight", "weight_decline")}
        priv[nm]["by_ros_mult"] = {str(m): stats("_x", "weight", df.ros_mult == m) for m in cfg["ros_multipliers"]}
        priv[nm]["share_weight_before_1537"] = round(float(df.loc[df._x <= 37, "weight"].sum()), 3)
        priv[nm]["share_weight_before_1528"] = round(float(df.loc[df._x <= 28, "weight"].sum()), 3)
        priv[nm]["min_any_run"] = C.hm(float(np.nanmin(df._x)))
    json.dump(priv, open(os.path.join(os.path.dirname(XP), "v52_private_points_summary.json"), "w"), indent=1, default=float)

# figure: v5 vs v5.2 at the reference points
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(9, 4.2))
for i, p in enumerate(PTS[:3]):
    for j, (lab, d) in enumerate((("v5", v5["points"][p]["scar_limited_cell_weighted"]["clock"]), ("v5.2", summ["points"][p]["weight"]), ("v5.2 decline", summ["points"][p]["weight_decline"]))):
        tm = lambda s: int(s.split(":")[0]) * 60 + int(s.split(":")[1]) - 900
        y = i * 4 + j
        ax.plot([tm(d["p10"]), tm(d["p90"])], [y, y], color=("#888", "#b5412b", "#2b5fb5")[j], lw=3)
        ax.plot(tm(d["median"]), y, "o", color="k"); ax.text(tm(d["p90"]) + 0.6, y, f'{lab}: {d["median"]} ({d["p10"]}-{d["p90"]})', va="center", fontsize=8.5)
    ax.text(25, i * 4 + 1, p, ha="right", va="center", fontsize=9.5, weight="bold")
ax.axvline(27.9, color="#555", ls=":", lw=1); ax.text(28.1, 11, "front at\nthe fire 15:28", fontsize=8, va="top")
ax.set_xlim(15, 75); ax.set_ylim(-1, 11.5); ax.set_yticks([]); ax.set_xlabel("minutes after 3:00 p.m. MDT, Oct. 17 (weighted median and 10-90%)")
ax.set_title("Fire arrival: v5 against v5.2 (faster spread and gust-surge runs added)", fontsize=10.5)
plt.tight_layout(); plt.savefig(os.path.join(OUT52, "fig_v5_vs_v52.png"), dpi=150)
print(json.dumps(summ["v5_comparison"], indent=1)); print(json.dumps(summ["by_factor"]["ros_mult"])); print(json.dumps(summ["implied_post_front_ros_kmh"]))
