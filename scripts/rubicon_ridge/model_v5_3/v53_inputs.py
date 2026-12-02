"""Rubicon Ridge v5.3 (IN DEVELOPMENT): wind schedules = v5.2's seven (v52_inputs.py) plus two with a westerly that reaches
the fire AHEAD of the main wind shift.

Why: v5 fits a moving cold front to nine stations and sensors and has it reach the fire at about 15:28. Before that it holds
the fire to the pre-front (south-westerly) model. But the airfield station CZWN, 15 km west, recorded its peak gust of 82 km/h
from 269 deg at 15:16, BEFORE its wind veered to the north-west. A strong westerly arriving at the fire ahead of the north-west
shift would push the fire east-south-east, straight at Range 15 and the road head (the nearest pre-front burned ground lies
about 296 deg from the road head). v5.2 tested a westerly surge only AFTER the front; v5.3 tests one BEFORE it.

  W8_prewest_obs   from LEAD minutes before the front reaches the fire: 61 km/h from 270 deg (61 km/h = CZWN's first post-front
                   mean; 270 = its gust direction), then W1 (CZWN observed) from the front onward.
  W9_prewest_315   the same westerly, then W4 (315 deg) from the front onward.
LEAD = 12 min (CZWN's gust at 15:16 against the fitted front at the fire at 15:28). This contradicts the fitted front timing on
purpose: it is a test of whether a pre-frontal westerly that the hourly and 10-minute station records could miss would get the
fire to the ranges by 3:28. Schedules are sampled from the moment the WESTERLY reaches the fire (t_fire - LEAD); v53_ensemble.py
passes t_fire - LEAD and moves the westerly line with the same front plane, LEAD minutes ahead of the front.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../model_v5_2")); sys.path.insert(0, os.path.join(HERE, "../model_v5"))
import v52_inputs as I52
SCHED = I52.g["SCHED"]; sample = I52.sample          # the dict sample() reads (v52_inputs keeps a copy in I52.SCHED)
LEAD = 12.0; WEST_KMH = 61.0; WEST_DIR = 270.0
PREWEST = {}
for name, base in (("W8_prewest_obs", "W1_czwn_obs"), ("W9_prewest_315", "W4_fixed315")):
    b = SCHED[base]
    spd = [(0, WEST_KMH), (LEAD - 0.01, WEST_KMH)] + [(t + LEAD, v) for t, v in b["spd"]]
    dirs = [(0, WEST_DIR), (LEAD - 0.01, WEST_DIR)] + [(t + LEAD, v) for t, v in b["dir"]]
    SCHED[name] = dict(kind="tau_station", spd=spd, dir=dirs,
                       note=f"westerly {WEST_KMH:.0f} km/h from {WEST_DIR:.0f} deg for {LEAD:.0f} min before the front, then {base}")
    PREWEST[name] = LEAD
