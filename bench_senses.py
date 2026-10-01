"""How many neurons does each sense recruit, and how big is the connectome for the browser?"""
import gzip
import time

import numpy as np

from flypoke import data as D
from flypoke import sim as S
from senses import SENSES

net = D.build_network()
n = net.neurons
print(f"network: {net.n:,} neurons, {net.W.nnz:,} connections")

active_union = set()
t_all = time.time()
for key, (label, sel, rate) in SENSES.items():
    idx = net.select(sel)
    t0 = time.time()
    rec = S.run(net, [S.Stimulus(idx, rate)], S.Params(t_run=500.0), n_trials=2, seed=0)
    r = rec.rates(net.n)
    act = np.flatnonzero(r >= 2.0)
    act = np.setdiff1d(act, idx)
    active_union |= set(act.tolist()) | set(idx.tolist())
    sc = n.iloc[act].super_class.value_counts().head(4).to_dict()
    dn = n.iloc[act]
    gf = r[net.select("cell_type=DNp01")]
    print(f"{key:8s} stim {len(idx):4d} -> active {len(act):5d}  {time.time()-t0:4.0f}s  "
          f"GF(DNp01)={gf.round(0).tolist()}  {sc}")
print(f"union of active+stimulated: {len(active_union):,} neurons ({time.time()-t_all:.0f}s)")

# connectome payload size estimate
W = net.W.tocsr()
w16 = np.round(W.data).astype(np.int16)
raw = W.indptr.astype(np.int32).tobytes() + W.indices.astype(np.int32).tobytes() + w16.tobytes()
print(f"CSR raw {len(raw)/1e6:.1f} MB, gzip {len(gzip.compress(raw, 6))/1e6:.1f} MB")
np.save("active_union.npy", np.array(sorted(active_union)))
