"""How much of the nervous system does each state background light up on its own?"""
import sys

import numpy as np

sys.argv.append("--noop")
import build_male as B
import sim_adapt as A

net = B.load_network()
adapt = np.zeros(B.N, bool); adapt[B.adapt_idx()] = True
kw = dict(adapt_mask=adapt, dA=B.ADAPT_DA, tau_a=B.ADAPT_TAU, w_syn=B.W_SYN)
rng = np.random.default_rng(0)
optic = B.by_type("T4a", "T5a")
wind = B.by_prefix("JO-C", "JO-E")
halt = B.by(**{"class": "mechanosensory_proprioceptive", "subclass": "haltere"})
wing = B.by(**{"class": "mechanosensory_proprioceptive", "subclass": "wing"})
legs = B.by(**{"class": "mechanosensory_proprioceptive", "subclass": ["chordotonal organ", "leg", "campaniform sensilla", "hair plate"]})


def measure(name, streams):
    t, i = A.run(net, streams, t_run=500, **kw)
    r = np.bincount(i.astype(np.int64), minlength=B.N) / 0.5
    driven = np.zeros(B.N, bool)
    for idx, _ in streams:
        driven[idx] = True
    resp = (r > 2) & ~driven
    wm = int((r[B.READ["wingmn"]] > 5).sum()); lm = int((r[B.READ["legmn"]] > 5).sum())
    t2, i2 = A.run(net, streams + [(B.SENSES["looming"][1], 100.0)], t_run=500, **kw)
    r2 = np.bincount(i2.astype(np.int64), minlength=B.N) / 0.5
    gf = np.round(r2[B.READ["gf"]]).astype(int).tolist(); tt = np.round(r2[B.READ["ttmn"]]).astype(int).tolist()
    print(f"{name:34s} driven={driven.sum():5d} responding={resp.sum():6d} wingMN={wm:2d} legMN={lm:3d} | +looming GF={gf} TTMn={tt}", flush=True)


o15 = rng.choice(optic, len(optic) * 15 // 100, replace=False)
o5 = rng.choice(optic, len(optic) * 5 // 100, replace=False)
measure("flight (current)", [(o15, 10.0), (wind, 20.0), (halt, 30.0), (wing, 20.0)])
measure("flight calm A", [(o5, 8.0), (wind, 10.0), (halt, 20.0), (wing, 10.0)])
measure("flight calm B", [(o5, 5.0), (wind, 8.0), (halt, 15.0), (wing, 8.0)])
measure("sitting (current)", [(legs, 8.0)])
measure("sitting calm", [(legs, 4.0)])
