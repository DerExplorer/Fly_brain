"""How much of the visual system lights up in flight for different optic-flow backgrounds (realistic model)?
Goal: visual system clearly busy (the whole world streams past), rest of the brain still calm, no false reactions.
"""
import sys

import numpy as np

sys.argv.append("--noop")
import build_male as B
import sim_adapt as A

net = B.load_network()
core = np.zeros(B.N, bool); core[B.adapt_idx()] = True
dA = np.where(core, B.ADAPT_DA, B.ADAPT_DA_ALL).astype(np.float32)
kw = dict(adapt_mask=np.ones(B.N, bool), dA=dA, tau_a=B.ADAPT_TAU, w_syn=B.W_SYN)
grp = np.array([B.group_of(s, c) for s, c in zip(B.col("superclass"), B.col("class"))])
VIS = B.GID["visual"]
rng = np.random.default_rng(0)
R = B.READ
mech = [(B.by_prefix("JO-C", "JO-E"), 10.0), (B.by(**{"class": "mechanosensory_proprioceptive", "subclass": "haltere"}), 20.0),
        (B.by(**{"class": "mechanosensory_proprioceptive", "subclass": "wing"}), 10.0)]
T4a = B.by_type("T4a", "T5a"); T4all = B.by_type("T4a", "T4b", "T4c", "T4d", "T5a", "T5b", "T5c", "T5d")
L = B.by_type("L1", "L2", "L3")
variants = {
    "current: 5% T4a/T5a @8": [(rng.choice(T4a, len(T4a) // 20, replace=False), 8.0)],
    "A: all T4a/T5a @10": [(T4a, 10.0)],
    "B: L1-L3 @8 + T4a/T5a @10": [(L, 8.0), (T4a, 10.0)],
    "C: L1-L3 @12 + all T4/T5 @6, T4a/T5a @12": [(L, 12.0), (T4all, 6.0), (T4a, 12.0)],
}
for name, vis in variants.items():
    t, i = A.run(net, vis + mech, t_run=1000, spont_hz=0.3, **kw)
    r = np.bincount(i.astype(np.int64), minlength=B.N) / 1.0
    act = r >= 2
    late = np.bincount((t // 250).astype(int), minlength=4)[:4]
    print(f"{name:42s} visual active {act[grp == VIS].mean() * 100:5.1f}% | rest of brain/cord active {act[grp != VIS].mean() * 100:4.1f}% "
          f"| spikes per 250 ms {late.tolist()} | GF={r[R['gf']].round().tolist()} MN9={r[R['mn9']].round().tolist()} "
          f"pIP10={r[R['pip10']].round().tolist()} wingMN={int((r[R['wingmn']] > 5).sum())}", flush=True)
