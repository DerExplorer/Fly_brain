import sys, numpy as np
sys.argv.append("--noop")
import build_male as B, sim_adapt as A
net = B.load_network(); R, SE = B.READ, B.SENSES
AL = np.zeros(net.n, bool); AL[B.by(**{"class": ["ALPN", "ALLN"]})] = True
sug2 = B.by_type("LB3b", "LB3c")
ps = lambda i, idx: [int(A.hz(i, [x], 500)) for x in idx[:2]]
for div in (1.96, 1.6, 1.4):
    kw = dict(adapt_mask=AL, dA=8, tau_a=300, w_syn=0.275 / div)
    t, i = A.run(net, [(SE["sugar"][1], 150)], 500, **kw); a = ps(i, R["mn9"])
    t, i = A.run(net, [(sug2, 150)], 500, **kw); b = ps(i, R["mn9"]); nb = len(np.unique(i))
    t, i = A.run(net, [(sug2, 150), (SE["bitter"][1], 150)], 500, **kw); c = ps(i, R["mn9"])
    t, i = A.run(net, [(SE["sugar"][1], 150)], 600, stim_ms=100, **kw); tail = int((t > 450).sum())
    t, i = A.run(net, [(SE["looming"][1], 100)], 500, **kw); gf = ps(i, R["gf"]); tt = ps(i, R["ttmn"])
    t, i = A.run(net, [(SE["co2"][1], 100)], 600, stim_ms=100, **kw); tail2 = int((t > 450).sum())
    print(f"w/{div}: MN9 LB3c={a} LB3b+c={b} (active {nb}) +bitter={c} | tail sugar={tail} co2={tail2} | GF={gf} TTMn={tt}", flush=True)
