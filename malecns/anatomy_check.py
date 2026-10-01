"""Anatomy sanity checks for the MaleCNS page frame (as written by build_male.py, before the page's 180-degree turn)."""
import sys

import numpy as np

sys.argv.append("--noop")
import build_male as B

t = B.t
pos = np.full((B.N, 3), np.nan)
for c in ("somaLocation", "tosomaLocation"):
    has = t[c].notna().to_numpy() & np.isnan(pos[:, 0])
    pos[has] = np.stack(t.loc[has, c].to_numpy()).astype(float) * 8.0
ok = ~np.isnan(pos[:, 0])
lo, hi = np.nanpercentile(pos[ok], 0.5, 0), np.nanpercentile(pos[ok], 99.5, 0)
center = (lo + hi) / 2
ap = int(np.argmax(hi - lo))
side = B.col("somaSide").to_numpy()
dL, dR = np.nanmean(pos[side == "L"], 0), np.nanmean(pos[side == "R"], 0)
rest = [a for a in range(3) if a != ap]
lr = max(rest, key=lambda a: abs(dL[a] - dR[a])); dv = next(a for a in rest if a != lr)
s_ap = -np.sign(np.nanmean(pos[B.READ["gf"], ap]) - center[ap]) or 1.0
s_lr = np.sign(dL[lr] - dR[lr]) or 1.0
s_dv = np.sign(np.nanmean(pos[B.by(**{"class": "Kenyon_Cell"}), dv]) - np.nanmean(pos[B.by_prefix("GNG"), dv])) or 1.0
M = np.zeros((3, 3)); M[0, ap] = s_ap; M[1, lr] = s_lr; M[2, dv] = s_dv
print(f"raw axes AP={ap} LR={lr} DV={dv}; signs {s_ap:+.0f} {s_lr:+.0f} {s_dv:+.0f}; det={np.linalg.det(M):+.0f} "
      f"({'proper rotation' if np.linalg.det(M) > 0 else 'MIRROR IMAGE'})")
P = (pos - center) / 1000 @ M.T      # x = posterior, y = left, z = dorsal (um)

# 1. neuromere order along the nerve cord and widths
nm = B.col("somaNeuromere").to_numpy()
for n in ["T1", "T2", "T3", "A1", "A2", "A3", "A4", "A8"]:
    m = (nm == n) & ok
    if m.any():
        q = P[m]
        print(f"  {n}: x={np.median(q[:, 0]):7.0f} um  width(LR 5-95%)={np.subtract(*np.percentile(q[:, 1], [95, 5])):5.0f}  "
              f"thickness(DV 5-95%)={np.subtract(*np.percentile(q[:, 2], [95, 5])):5.0f}  n={m.sum()}")
vnc = np.isin(B.col("superclass").to_numpy(), ["vnc_intrinsic", "vnc_motor", "vnc_efferent", "ascending_neuron"]) & ok
brain = np.isin(B.col("superclass").to_numpy(), ["cb_intrinsic"]) & ok
ext = lambda m: np.subtract(*np.percentile(P[m], [98, 2], axis=0))
print(f"nerve cord extent (AP, LR, DV) um: {ext(vnc).round()}; central brain: {ext(brain).round()}")
# 4. neck vs GNG: GNG somata should sit low (ventral) and at the back of the brain, next to the neck
gng = B.by_prefix("GNG"); kc = B.by(**{"class": "Kenyon_Cell"})
print(f"dorsal-ventral z: Kenyon cells {np.nanmedian(P[kc, 2]):.0f}, GNG {np.nanmedian(P[gng, 2]):.0f}, "
      f"nerve cord {np.nanmedian(P[vnc, 2]):.0f}, brain {np.nanmedian(P[brain, 2]):.0f}")
# 7. left/right: soma side labels vs position; giant fibre instances
gf = B.READ["gf"]
print("giant fibre:", [(B.t.instance[i], round(float(P[i, 1]), 0)) for i in gf], "(y>0 should be the fly's left)")
ab = B.by_prefix("AB")   # asymmetrical body neurons if typed
print("left-labelled somata mean y:", round(float(np.nanmean(P[side == "L", 1])), 0), " right:", round(float(np.nanmean(P[side == "R", 1])), 0))
