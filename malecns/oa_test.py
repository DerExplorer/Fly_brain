"""Octopamine as the mechanism of arousal: replace the manual visual threshold shift of walking/flight by OA modulation."""
import sys
import numpy as np
import scipy.sparse as sp
sys.argv.append("--noop")
import build_male as B, sim_adapt as A
k = float(sys.argv[1]); m0 = float(sys.argv[2])
net = B.load_network()
core = np.zeros(B.N, bool); core[B.adapt_idx()] = True
motor = np.isin(B.col("superclass").to_numpy(), ["cb_motor", "vnc_motor", "vnc_efferent"])
dA = np.where(core, B.ADAPT_DA, np.where(motor, 0.0, B.ADAPT_DA_ALL)).astype(np.float32)
kw = dict(adapt_mask=np.ones(B.N, bool), dA=dA, tau_a=B.ADAPT_TAU, w_syn=B.W_SYN)
grp = np.array([B.group_of(s, c) for s, c in zip(B.col("superclass"), B.col("class"))]); VIS = grp == B.GID["visual"]
R = B.READ; GATE = np.concatenate([R["mn9"], R["ttmn"], R["pip10"], R["dpr1"]])
oa_idx = np.flatnonzero((B.t.nt == "octopamine").to_numpy())
Woa = abs(net.W).tocsr()[oa_idx].T.tocsr()              # N x n_oa synapse counts
tot = np.asarray(Woa.sum(axis=1)).ravel(); tot[tot == 0] = 1
OM = sp.diags(1 / tot) @ Woa                            # rows sum to 1 for neurons with OA input
OA = (oa_idx, OM.tocsr(), k, m0, 1000.0)
def thr_for(st, manual_visual):
    t = np.zeros(B.N, np.float32); m = B.STATE_THR.get(st, {})
    t[:] += m.get("all", 0); t[GATE] += 1e6 if m.get("gate") else 0
    if manual_visual: t[VIS] += m.get("visual", 0)
    return t
flick = B.SENSES["flicker"][1]
for label, manual, oa in [("manual visual shift (current)", True, None), (f"octopamine k={k} m0={m0}", False, OA)]:
    row = []
    for st in ["rest", "walk", "flight"]:
        bg = [(i, r) for _, i, r in B.STATES[st]]; tr = []
        t, i = A.run(net, bg + [(flick, 30.0)], t_run=1500, spont_hz=B.SPONT[st], thr=thr_for(st, manual), oa=oa, oa_trace=tr, **kw)
        late = t > 1000                                   # after OA has built up
        r = np.bincount(i[late].astype(np.int64), minlength=B.N) / 0.5
        per = np.bincount((t // 500).astype(int), minlength=3)[:3] / 0.5 / B.N
        row.append(f"{st}: visual>2Hz {int(((r > 2) & VIS).sum()):5d}, bg {' '.join(f'{x:.2f}' for x in per)}, OA level {tr[-1] if tr else 0:.1f} "
                   f"MN9={int(r[R['mn9']].max())} TTMn={int(r[R['ttmn']].max())}")
    print(label + "\n   " + "\n   ".join(row), flush=True)
