"""Tune a 5-step brain-state slider: reaction only < sleep < resting < walking < flight (realistic model).

Literature: deep sleep lowers activity and reactivity across the brain (Tainton-Heap et al. 2021);
walking raises activity in most neuron classes (Aimon et al. 2023); flight is the most aroused state, with
boosted visual gain (Maimon et al. 2010). Each state = spontaneous rate + sensory background (+ stimulus gain).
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
R = B.READ
legs = B.by(**{"class": "mechanosensory_proprioceptive", "subclass": ["chordotonal organ", "leg", "campaniform sensilla", "hair plate"]})
L = B.by_type("L1", "L2", "L3")
T4a = B.by_type("T4a", "T5a")
T4o = B.by_type("T4b", "T4c", "T4d", "T5b", "T5c", "T5d")
wind = B.by_prefix("JO-C", "JO-E")
halt = B.by(**{"class": "mechanosensory_proprioceptive", "subclass": "haltere"})
wing = B.by(**{"class": "mechanosensory_proprioceptive", "subclass": "wing"})

STATES = {   # name: (spontaneous Hz, background streams, stimulus gain)
    "reaction": (0.0, [], 1.0),
    "sleep": (0.05, [], 0.4),
    "rest": (0.2, [(legs, 6.0)], 1.0),
    "walk": (0.3, [(legs, 20.0), (L, 4.0), (T4a, 6.0)], 1.0),
    "flight": (0.4, [(L, 10.0), (T4a, 12.0), (T4o, 3.0), (wind, 15.0), (halt, 30.0), (wing, 20.0)], 1.0),
}
loom = B.SENSES["looming"][1]
for name, (sp, bg, gain) in STATES.items():
    if bg or sp:
        t, i = A.run(net, bg, t_run=2000, spont_hz=sp, **kw)
        r = np.bincount(i.astype(np.int64), minlength=B.N) / 2.0
        act = r >= 1
        per = np.bincount((t // 500).astype(int), minlength=4)[:4] / 0.5 / B.N
        bgtxt = (f"mean {r.mean():.2f} Hz [{' '.join(f'{x:.2f}' for x in per)}] | visual active {act[grp == VIS].mean() * 100:4.1f}% | "
                 f"rest active {act[grp != VIS].mean() * 100:4.1f}% | false: GF={r[R['gf']].round().tolist()} MN9={r[R['mn9']].round().tolist()} "
                 f"pIP10={r[R['pip10']].round().tolist()} wingMN={int((r[R['wingmn']] > 5).sum())} legMN={int((r[R['legmn']] > 5).sum())}")
    else:
        bgtxt = "silent"
    t, i = A.run(net, bg + [(loom, 100.0 * gain)], t_run=500, spont_hz=sp, **kw)
    r = np.bincount(i.astype(np.int64), minlength=B.N) / 0.5
    print(f"{name:8s} {bgtxt}\n         looming x{gain}: GF={r[R['gf']].round().tolist()} TTMn={r[R['ttmn']].round().tolist()}", flush=True)
