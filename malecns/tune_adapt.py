"""Pick an adaptation scheme that stops runaway loops but keeps the known sensorimotor results."""
import sys
import time

import numpy as np

sys.argv.append("--noop")
import build_male as B
import sim_adapt as A

net = B.load_network()
R, SE = B.READ, B.SENSES
AL = np.zeros(net.n, bool); AL[B.by(**{"class": ["ALPN", "ALLN"]})] = True
ASC = np.zeros(net.n, bool); ASC[B.by(superclass="ascending_neuron")] = True
ALL = np.ones(net.n, bool)

schemes = {
    "calibrated, none": (None, 0, 300),
    "calibrated, AL": (AL, 8, 300),
    "calibrated, AL+asc": (AL | ASC, 8, 300),
}


def per_side(ids, idx, ms):
    return [int(A.hz(ids, [i], ms)) for i in idx[:2]]


for name, (mask, dA, tau) in schemes.items():
    t0 = time.time()
    if isinstance(mask, str):  # mixed: strong in loop cores, mild elsewhere -> emulate via two passes is not possible; use dA per neuron
        mask = ALL; dA = np.where(AL | ASC, 8.0, 2.0).astype(np.float32)
    kw = dict(adapt_mask=mask, dA=dA, tau_a=tau, w_syn=0.275 / 1.96)
    # 1) does activity die out after a 100 ms sugar pulse?
    t, i = A.run(net, [(SE["sugar"][1], 150)], t_run=600, stim_ms=100, **kw)
    tail = int((t > 450).sum())
    # 2) known results with a sustained stimulus (500 ms)
    t, i = A.run(net, [(SE["sugar"][1], 150)], t_run=500, **kw); mn9 = per_side(i, R["mn9"], 500); act_s = len(np.unique(i))
    t, i = A.run(net, [(SE["looming"][1], 100)], t_run=500, **kw); gf = per_side(i, R["gf"], 500); tt = per_side(i, R["ttmn"], 500)
    t, i = A.run(net, [(SE["courtship"][1], 60)], t_run=500, **kw); pip = per_side(i, R["pip10"], 500); dpr = per_side(i, R["dpr1"], 500)
    t, i = A.run(net, [(SE["bitter"][1], 150)], t_run=500, **kw); pip_b = per_side(i, R["pip10"], 500)
    print(f"{name:22s} tail after pulse={tail:7d}  sugar: MN9={mn9} active={act_s:6d} | looming: GF={gf} TTMn={tt} | "
          f"P1: pIP10={pip} dPR1={dpr} | bitter: pIP10={pip_b}  ({time.time() - t0:.0f}s)", flush=True)
