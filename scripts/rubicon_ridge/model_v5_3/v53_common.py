"""Rubicon Ridge v5.3 (IN DEVELOPMENT): v5's spread engine plus ember spotting.

spread_v53() is spread_v5() (../model_v5/v5_common.py) with one addition. When a cell burns after the front (or after the
pre-front westerly in W8/W9) and it was burning within ACT minutes of the front reaching it, it throws embers downwind:
three target cells at distance spot_d along the head direction and 15 deg either side. Each target ignites at
    departure + spot_delay + spot_d / (wind speed)
if that is earlier than its surface arrival. Deterministic: every qualifying cell spots, so this is an upper bound on how much
spotting at that distance and delay can speed the fire, not a probability model. spot_d = 0 is v5 exactly.
Embers land only on burnable cells (fuel mask); a spot fire then spreads like any other burning cell.
"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../model_v5"))
import numpy as np
import v5_common as C
import numba as nb
from v5_common import _hpush, _hpop

@nb.njit(cache=True)
def spread_v53(seed_t, tf, fuel, rfac, head_rad, ros, ecc, ws_kmh, t_fire, t_end, dy, dx, dist, brg,
               spot_d, spot_delay, res, act):
    H, W = seed_t.shape
    arr = seed_t.astype(np.float64)
    cap = H * W * 4
    hk = np.empty(cap, np.float64); hv = np.empty(cap, np.int64); n_h = 0
    for i in range(H):
        for j in range(W):
            if np.isfinite(arr[i, j]):
                n_h = _hpush(hk, hv, n_h, arr[i, j], i * W + j)
    n = ros.shape[0]; K = dy.shape[0]
    side = math.radians(15.0)
    while n_h > 0:
        t = hk[0]; c = hv[0]
        n_h = _hpop(hk, hv, n_h)
        i = c // W; j = c % W
        if t > arr[i, j]:
            continue
        td = t if t > tf[i, j] else tf[i, j]
        if td > t_end:
            continue
        k = int((td - t_fire) / 0.25)
        if k < 0: k = 0
        if k >= n: k = n - 1
        h = head_rad[k]; R = ros[k]; e = ecc[k]
        for q in range(K):
            a = i + dy[q]; b = j + dx[q]
            if a < 0 or a >= H or b < 0 or b >= W or not fuel[a, b]:
                continue
            r = R * rfac[a, b] * (1 - e) / (1 - e * math.cos(brg[q] - h))
            nt = td + dist[q] / r
            if nt < arr[a, b]:
                arr[a, b] = nt
                if n_h + 4 >= hk.shape[0]:
                    hk2 = np.empty(2 * hk.shape[0], np.float64); hv2 = np.empty(2 * hk.shape[0], np.int64)
                    hk2[:n_h] = hk[:n_h]; hv2[:n_h] = hv[:n_h]; hk = hk2; hv = hv2
                n_h = _hpush(hk, hv, n_h, nt, a * W + b)
        # embers: only from cells burning around or after the front (not the long burned-out interior of the pre-front fire)
        if spot_d > 0 and t >= tf[i, j] - act:
            v = ws_kmh[k] * 1000.0 / 60.0            # m/min, embers carried at the wind speed
            if v > 1.0:
                for s in range(3):
                    ang = h + (s - 1) * side
                    a = i - int(round(spot_d * math.cos(ang) / res)); b = j + int(round(spot_d * math.sin(ang) / res))
                    if a < 0 or a >= H or b < 0 or b >= W or not fuel[a, b]:
                        continue
                    nt = td + spot_delay + spot_d / v
                    if nt < arr[a, b]:
                        arr[a, b] = nt
                        if n_h + 4 >= hk.shape[0]:
                            hk2 = np.empty(2 * hk.shape[0], np.float64); hv2 = np.empty(2 * hk.shape[0], np.int64)
                            hk2[:n_h] = hk[:n_h]; hv2[:n_h] = hv[:n_h]; hk = hk2; hv = hv2
                        n_h = _hpush(hk, hv, n_h, nt, a * W + b)
    return arr
