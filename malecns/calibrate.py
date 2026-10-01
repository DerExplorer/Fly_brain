"""Compare synapse counts of matched cell types in FlyWire (v783) and MaleCNS to calibrate the synaptic weight."""
import os
import sys

import numpy as np
import pandas as pd

sys.argv.append("--noop")
import build_male as B

os.environ.setdefault("FLYPOKE_DATA", str(B.HERE.parent.parent / "flypoke" / "data"))
from flypoke import data as D

fw = D.build_network()
fw_in = np.asarray(abs(fw.W).sum(axis=0)).ravel()       # total input synapses (connections >= 5)
fw_df = pd.DataFrame({"type": fw.neurons.cell_type.astype("string"), "inp": fw_in}).dropna()
fw_mean = fw_df.groupby("type").inp.mean()

mc = B.load_network()
mc_in = np.asarray(abs(mc.W).sum(axis=0)).ravel()
mc_df = pd.DataFrame({"type": B.col("flywireType"), "inp": mc_in, "sc": B.col("superclass")})
mc_df = mc_df[(mc_df.type != "") & ~mc_df.type.str.contains(",")]
mc_df = mc_df[mc_df.sc.isin(["cb_intrinsic", "descending_neuron", "visual_projection", "cb_motor"])]  # brain only
mc_mean = mc_df.groupby("type").inp.mean()

both = pd.concat([fw_mean.rename("fw"), mc_mean.rename("mc")], axis=1).dropna()
both = both[(both.fw > 50) & (both.mc > 50)]
r = (both.mc / both.fw)
print(f"matched types: {len(both)}; MaleCNS/FlyWire input-synapse ratio: median {r.median():.2f}, IQR {r.quantile(.25):.2f}-{r.quantile(.75):.2f}")
for t in ["DNp01", "MN9", "LPLC2", "KCg-m", "EPG", "pIP10"]:
    if t in both.index:
        print(f"  {t}: FlyWire {both.fw[t]:.0f}  MaleCNS {both.mc[t]:.0f}  ratio {r[t]:.2f}")
