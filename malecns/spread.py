"""How far does each sense spread in the current (calibrated) MaleCNS model, and through which regions?"""
import sys

import numpy as np

sys.argv.append("--noop")
import build_male as B
import sim_adapt as A

net = B.load_network()
adapt = np.zeros(B.N, bool); adapt[B.adapt_idx()] = True
kw = dict(adapt_mask=adapt, dA=B.ADAPT_DA, tau_a=B.ADAPT_TAU, w_syn=B.W_SYN)
grp = np.array([B.group_of(s, c) for s, c in zip(B.col("superclass"), B.col("class"))])
names = [k for k, _ in B.GROUPS]

for key, (label, idx, rate) in B.SENSES.items():
    # 100 ms pulse, as the page's default, observed for 300 ms
    t, i = A.run(net, [(idx, rate)], t_run=300, stim_ms=100, **kw)
    fired = np.setdiff1d(np.unique(i), idx)
    g = np.bincount(grp[fired], minlength=len(names))
    top = B.col("type").to_numpy()[fired]
    tt = dict(zip(*np.unique(top, return_counts=True)))
    toptypes = sorted(tt.items(), key=lambda x: -x[1])[:6]
    print(f"{key:9s} stim={len(idx):4d} fired={len(fired):5d}  " + " ".join(f"{n}={c}" for n, c in zip(names, g) if c)
          + f"\n          top types: {toptypes}", flush=True)
