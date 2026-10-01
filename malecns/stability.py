"""Does background activity stay stable, and how long does each 100 ms pulse keep ringing? (realistic rules)
usage: stability.py <dA_all> ; dA_all = extra spike-frequency adaptation for every neuron (0 = current model)
"""
import sys

import numpy as np

sys.argv.append("--noop")
import build_male as B
import sim_adapt as A

dA_all = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != "--noop" else 0.0
net = B.load_network()
core = np.zeros(B.N, bool); core[B.adapt_idx()] = True
# per-neuron adaptation: strong in the antennal lobe / ascending loop cores, optional mild adaptation everywhere else
dA = np.where(core, B.ADAPT_DA, dA_all).astype(np.float32)
mask = np.ones(B.N, bool) if dA_all > 0 else core
kw = dict(adapt_mask=mask, dA=dA, tau_a=B.ADAPT_TAU, w_syn=B.W_SYN)
R = B.READ
rng = np.random.default_rng(0)
optic = B.by_type("T4a", "T5a")
flight = [(rng.choice(optic, len(optic) * 5 // 100, replace=False), 8.0), (B.by_prefix("JO-C", "JO-E"), 10.0),
          (B.by(**{"class": "mechanosensory_proprioceptive", "subclass": "haltere"}), 20.0),
          (B.by(**{"class": "mechanosensory_proprioceptive", "subclass": "wing"}), 10.0)]
sitting = [(B.by(**{"class": "mechanosensory_proprioceptive", "subclass": ["chordotonal organ", "leg", "campaniform sensilla", "hair plate"]}), 8.0)]

print(f"extra adaptation everywhere dA={dA_all}")
for name, bg, sp in [("sitting", sitting, 0.2), ("flight", flight, 0.3)]:
    t, i = A.run(net, bg, t_run=5000, spont_hz=sp, **kw)
    bins = np.bincount((t // 500).astype(int), minlength=10)[:10] / 0.5 / B.N
    print(f"{name:8s} mean rate per 0.5 s: " + " ".join(f"{b:.2f}" for b in bins) + " Hz", flush=True)

for key, (label, idx, rate) in B.SENSES.items():
    t, i = A.run(net, [(idx, rate)], t_run=1000, stim_ms=100, **kw)
    stim = np.isin(i, idx)
    t2 = t[~stim]
    if len(t2) == 0:
        print(f"{key:9s} no response"); continue
    h = np.bincount((t2 // 10).astype(int), minlength=100)[:100]
    peak = h.max(); last = np.flatnonzero(h > peak * 0.05)
    end = (last.max() + 1) * 10 if len(last) else 0
    print(f"{key:9s} peak {peak:6d} spikes/10ms, response lasts until ~{end} ms (stimulus ends at 100 ms)", flush=True)

# key responses with this adaptation (must survive)
hz = lambda i, idx, ms: [int(A.hz(i, [x], ms)) for x in idx[:2]]
KC = B.by(**{"class": "Kenyon_Cell"})
t, i = A.run(net, [(B.SENSES["fruit"][1], 150.0)], t_run=300, stim_ms=100, **kw); kc = np.isin(KC, np.unique(i)).mean() * 100
t, i = A.run(net, [(B.SENSES["sugar"][1], 150.0)], t_run=500, **kw); mn9 = hz(i, R["mn9"], 500)
t, i = A.run(net, [(B.SENSES["looming"][1], 100.0)], t_run=500, **kw); gf = hz(i, R["gf"], 500); tt = hz(i, R["ttmn"], 500)
t, i = A.run(net, [(B.SENSES["courtship"][1], 60.0)], t_run=500, **kw); pip = hz(i, R["pip10"], 500)
print(f"responses: vinegar KC {kc:.1f}% | sugar MN9={mn9} | looming GF={gf} TTMn={tt} | P1 pIP10={pip}", flush=True)
