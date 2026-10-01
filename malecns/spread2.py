import sys, numpy as np
sys.argv.append("--noop")
import build_male as B, sim_adapt as A
net = B.load_network()
adapt = np.zeros(B.N, bool); adapt[B.adapt_idx()] = True
kw = dict(adapt_mask=adapt, dA=B.ADAPT_DA, tau_a=B.ADAPT_TAU, w_syn=B.W_SYN)
grp = np.array([B.group_of(s, c) for s, c in zip(B.col("superclass"), B.col("class"))])
AL, MB = B.GID["al"], B.GID["mb"]
out = []
for key in ["bitter", "fruit", "co2", "heat", "sugar", "sound"]:
    idx, rate = B.SENSES[key][1], B.SENSES[key][2]
    t, i = A.run(net, [(idx, rate)], t_run=300, stim_ms=100, **kw)
    f = np.setdiff1d(np.unique(i), idx); g = np.bincount(grp[f], minlength=len(B.GROUPS))
    out.append(f"{key}={len(f)}(AL {g[AL]}, MB {g[MB]})")
ps = lambda i, idx: [int(A.hz(i, [x], 500)) for x in idx[:2]]
t, i = A.run(net, [(B.SENSES["sugar"][1], 150)], 500, **kw); mn9 = ps(i, B.READ["mn9"])
t, i = A.run(net, [(B.SENSES["looming"][1], 100)], 500, **kw); tt = ps(i, B.READ["ttmn"])
t, i = A.run(net, [(B.SENSES["courtship"][1], 60)], 500, **kw); pip = ps(i, B.READ["pip10"])
pn = lambda i, ty: int(np.isin(np.unique(i), B.by_type(*ty)).sum())
t, i = A.run(net, [(B.SENSES["fruit"][1], 100)], 300, stim_ms=100, **kw)
extra = f" | fruit PNs: DM1={pn(i, ['DM1_lPN'])} DM4={pn(i, ['DM4_adPN', 'DM4_vPN'])} allPN={int(np.isin(np.unique(i), B.by(**{'class': 'ALPN'})).sum())}"
print(f"UNCLEAR_SIGN={B.UNCLEAR_SIGN} LN_INH={B.LN_INHIBITORY}: " + "  ".join(out) + f" | MN9={mn9} TTMn={tt} pIP10={pip}" + extra, flush=True)
