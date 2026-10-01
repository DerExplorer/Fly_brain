import sys, numpy as np
sys.argv.append("--noop")
import build_male as B, sim_adapt as A
net = B.load_network(); R, SE = B.READ, B.SENSES
AL = np.zeros(net.n, bool); AL[B.by(**{"class": ["ALPN", "ALLN"]})] = True
ASC = np.zeros(net.n, bool); ASC[B.by(superclass="ascending_neuron")] = True
sug2 = B.by_type("LB3b", "LB3c")
ps = lambda i, idx: [int(A.hz(i, [x], 500)) for x in idx[:2]]
for name, mask, dA, div in [("AL+asc dA8 /1.6", AL | ASC, 8, 1.6), ("AL+asc dA16 /1.6", AL | ASC, 16, 1.6), ("AL+asc dA8 /1.75", AL | ASC, 8, 1.75)]:
    kw = dict(adapt_mask=mask, dA=dA, tau_a=300, w_syn=0.275 / div)
    t, i = A.run(net, [(sug2, 150)], 500, **kw); b = ps(i, R["mn9"])
    t, i = A.run(net, [(sug2, 150), (SE["bitter"][1], 150)], 500, **kw); c = ps(i, R["mn9"])
    t, i = A.run(net, [(SE["co2"][1], 100)], 600, stim_ms=100, **kw); tail2 = int((t > 450).sum())
    t, i = A.run(net, [(SE["fruit"][1], 100)], 600, stim_ms=100, **kw); tail3 = int((t > 450).sum())
    t, i = A.run(net, [(SE["looming"][1], 100)], 500, **kw); gf = ps(i, R["gf"]); tt = ps(i, R["ttmn"])
    t, i = A.run(net, [(SE["courtship"][1], 60)], 500, **kw); pip = ps(i, R["pip10"])
    print(f"{name}: MN9 sugar={b} +bitter={c} | tail co2={tail2} fruit={tail3} | GF={gf} TTMn={tt} | P1 pIP10={pip}", flush=True)
