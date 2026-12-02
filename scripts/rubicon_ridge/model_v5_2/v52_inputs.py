"""Rubicon Ridge v5.2: wind schedules = v5's five (v5_inputs.py, executed unchanged except for output and input paths)
plus two gust-surge schedules for the first minutes after the front.

Why: v5 drives the fire with SUSTAINED 10 m wind only. At the front the CZWN station recorded its peak gust, 82 km/h from 269 deg
(15:16, the front's arrival there), against a first-half-hour sustained mean of about 61 km/h. Grass fires respond to wind within
seconds, so the first minutes behind a gust front can spread faster than a sustained-wind model allows. v5.2 tests that with:
  W6_surge_obs   first 15 min after the front at the fire: 72 km/h (midway between the 61 km/h sustained mean and the 82 km/h gust)
                 from 275 deg veering to 290; then W1 (CZWN observed) exactly.
  W7_surge_315   the same surge, then W4 (315 deg, v4's and v5's best-fitting direction).
Nothing else about the schedules changes. v5's files are not touched: front_plane.json etc. are written to a scratch folder.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
V5 = os.path.join(HERE, "../model_v5")
sys.path.insert(0, V5)
import v5_common as C
SCR = os.path.join(C.SCRATCH, "v52_inputs"); os.makedirs(SCR, exist_ok=True)
src = open(os.path.join(V5, "v5_inputs.py")).read()
src = src.replace('if __name__ == "__main__":', 'if False:')
src = src.replace("os.makedirs(OUT, exist_ok=True)", f"OUT = r'{SCR}'; os.makedirs(OUT, exist_ok=True)")
# the station key-variable table lives in part 1 of the archive when it is missing here
alt = os.path.join(C.V4REPO, "data/rubicon-ridge/raw/eccc_swob/swob_hourly_key_vars.csv")
if not os.path.exists(os.path.join(C.REPO, "data/rubicon-ridge/raw/eccc_swob/swob_hourly_key_vars.csv")):
    src = src.replace('os.path.join(RAW, "eccc_swob/swob_hourly_key_vars.csv")', repr(alt))
g = {"__name__": "v5_inputs_for_v52", "__file__": os.path.join(V5, "v5_inputs.py")}
exec(compile(src, "v5_inputs.py", "exec"), g)
SCHED = dict(g["SCHED"]); sample5 = g["sample"]

SURGE_MIN = 15.0; SURGE_KMH = 72.0
def _with_surge(base):
    s = SCHED[base]
    spd = [(0, SURGE_KMH), (SURGE_MIN, SURGE_KMH)] + [(t, v) for t, v in s["spd"] if t > SURGE_MIN]
    dirs = [(0, 275.0), (SURGE_MIN, 290.0)] + [(t, v) for t, v in s["dir"] if t > SURGE_MIN]
    if base == "W1_czwn_obs":   # make sure the hand-over at SURGE_MIN lands on W1's own values
        import numpy as np
        k = np.array(s["spd"], float); spd[1] = (SURGE_MIN, SURGE_KMH)
        spd.insert(2, (SURGE_MIN + 1, float(np.interp(SURGE_MIN + 1, k[:, 0], k[:, 1]))))
    return spd, dirs
for name, base, note in (("W6_surge_obs", "W1_czwn_obs", "gust surge 72 km/h 275->290 deg for 15 min after the front, then CZWN observed"),
                         ("W7_surge_315", "W4_fixed315", "gust surge 72 km/h 275->290 deg for 15 min after the front, then 315 deg / 48 km/h")):
    spd, dirs = _with_surge(base)
    if base == "W4_fixed315":
        dirs = [(0, 275.0), (SURGE_MIN, 290.0), (SURGE_MIN + 1, 315.0), (254, 315.0)]
        spd = [(0, SURGE_KMH), (SURGE_MIN, SURGE_KMH), (SURGE_MIN + 1, 48.0)] + [(t, v) for t, v in SCHED[base]["spd"] if t > SURGE_MIN + 1]
    SCHED[name] = dict(kind="tau_station", spd=spd, dir=dirs, note=note)
g["SCHED"].update(SCHED)          # sample() reads SCHED from its own module globals
sample = g["sample"]
