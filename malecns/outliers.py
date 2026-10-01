"""Which displayed points lie outside the tissue (synapse-filled neuropil + cell-body rind), and why?"""
import sys

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

sys.argv.append("--noop")
import build_male as B
import skeletons as SK

t = B.t
N = B.N
src = np.full(N, "none", object)
pos = np.full((N, 3), np.nan)
for c, name in (("somaLocation", "soma"), ("tosomaLocation", "tosoma")):
    has = t[c].notna().to_numpy() & np.isnan(pos[:, 0])
    pos[has] = np.stack(t.loc[has, c].to_numpy()).astype(float) * 8.0
    src[has] = name
need = np.flatnonzero(np.isnan(pos[:, 0]))
sk = SK.fetch_many(t.bodyId.to_numpy()[need], label="skeletons")
for i in need:
    s = sk.get(int(t.bodyId[i]))
    if s is not None:
        pos[i] = s[0].mean(0); src[i] = "skeleton centroid"
print("position source:", pd.Series(src).value_counts().to_dict())
print(f"traced neurons in the model: {N:,} (MaleCNS v1.0 lists {len(B.ann):,} bodies incl. untraced fragments/glia)")

syn = np.load(B.DATA / "syn" / "points_nm.npy")
tree = cKDTree(syn)
d, _ = tree.query(pos)
d_um = d / 1000
print("distance of each neuron's point to the nearest synapse (um): median "
      f"{np.median(d_um):.1f}, 95% {np.percentile(d_um, 95):.1f}, 99% {np.percentile(d_um, 99):.1f}")
far = d_um > 30
print(f"points more than 30 um from any synapse: {far.sum():,}")
df = pd.DataFrame({"src": src[far], "super": B.col("superclass").to_numpy()[far], "type": B.col("type").to_numpy()[far],
                   "side": B.col("somaSide").to_numpy()[far], "nerve": B.col("entryNerve").to_numpy()[far]})
print("  by position source:", df.src.value_counts().to_dict())
print("  by superclass:", df["super"].value_counts().head(8).to_dict())
print("  top types:", df["type"].value_counts().head(15).to_dict())
print("  entry nerves:", df.nerve.value_counts().head(10).to_dict())

# lamina: is the thin crescent at the optic-lobe edge the lamina?
for ty in ["L1", "L2", "L3", "L4", "L5", "R1-R6", "C2", "C3", "T1", "Lawf2", "Mi1", "Tm1"]:
    m = (B.col("type") == ty).to_numpy()
    if m.any():
        side = B.col("somaSide").to_numpy()[m]
        print(f"  {ty:6s}: n={m.sum():5d}  L={int((side == 'L').sum())} R={int((side == 'R').sum())} "
              f"median dist to synapses {np.median(d_um[m]):5.1f} um", flush=True)
