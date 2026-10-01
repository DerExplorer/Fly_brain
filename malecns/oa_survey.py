"""Octopaminergic neurons in MaleCNS: who they are, where they project, and are they active in flight?"""
import sys

import numpy as np

sys.argv.append("--noop")
import build_male as B
import sim_adapt as A

t = B.t
oa = np.flatnonzero((t.nt == "octopamine").to_numpy())
print(f"octopaminergic neurons: {len(oa)}")
print("  types:", t.iloc[oa].type.astype(str).value_counts().head(20).to_dict())
print("  superclass:", t.iloc[oa].superclass.astype(str).value_counts().to_dict())
net = B.load_network()
W = abs(net.W).tocsr()
sub = W[oa]
targets = np.unique(sub.indices)
grp = np.array([B.group_of(s, c) for s, c in zip(B.col("superclass"), B.col("class"))])
tg = np.bincount(grp[targets], minlength=len(B.GROUPS))
print(f"  targets (direct synaptic partners): {len(targets)}; by region:", {k: int(c) for (k, _), c in zip(B.GROUPS, tg) if c})
syn_by_region = np.bincount(grp[sub.indices], weights=sub.data, minlength=len(B.GROUPS))
print("  OA output synapses by region:", {k: int(c) for (k, _), c in zip(B.GROUPS, syn_by_region) if c})
vis_types = t.iloc[np.intersect1d(targets, np.flatnonzero(grp == B.GID["visual"]))].type.astype(str).value_counts().head(12).to_dict()
print("  visual targets (top types):", vis_types)

core = np.zeros(B.N, bool); core[B.adapt_idx()] = True
motor = np.isin(B.col("superclass").to_numpy(), ["cb_motor", "vnc_motor", "vnc_efferent"])
dA = np.where(core, B.ADAPT_DA, np.where(motor, 0.0, B.ADAPT_DA_ALL)).astype(np.float32)
kw = dict(adapt_mask=np.ones(B.N, bool), dA=dA, tau_a=B.ADAPT_TAU, w_syn=B.W_SYN)
for st in ["rest", "walk", "flight"]:
    bg = [(i, r) for _, i, r in B.STATES[st]]
    _, i = A.run(net, bg, t_run=1000, spont_hz=B.SPONT[st], **kw)
    r = np.bincount(i.astype(np.int64), minlength=B.N)[oa]
    print(f"  {st:7s}: OA neurons firing >=2 Hz: {(r >= 2).sum()}/{len(oa)}, mean {r.mean():.1f} Hz", flush=True)
