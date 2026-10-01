"""State-dependent reactions: does each brain state respond like a real fly? (realistic model)

Mechanisms (per state): threshold shift for all neurons (sleep: harder to excite), lower threshold of the visual
system (walking, more so flight: visual gain up), motor gating in flight (no jumping, swallowing or singing:
legs tucked, proboscis retracted, wings busy) and per-sense stimulus gain (sleep: weak; flight: no tasting).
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
VIS = grp == B.GID["visual"]
R = B.READ
GATE_FLIGHT = np.concatenate([R["mn9"], R["ttmn"], R["pip10"], R["dpr1"]])

def thr_for(state, sleep=1.5, walk_vis=-0.4, flight_vis=-1.0):
    t = np.zeros(B.N, np.float32)
    if state == "sleep": t[:] = sleep
    if state == "walk": t[VIS] = walk_vis
    if state == "flight": t[VIS] = flight_vis; t[GATE_FLIGHT] = 30.0
    return t

GAIN = {"sleep": {"*": 0.6}, "flight": {"sugar": 0.3, "female": 0.5}}
def g(state, sense): return GAIN.get(state, {}).get(sense, GAIN.get(state, {}).get("*", 1.0))

tests = {"looming": "looming", "sugar": "sugar", "female": "female", "flicker": "flicker"}
for st in ["reaction", "sleep", "rest", "walk", "flight"]:
    bg = [(i, r) for _, i, r in B.STATES[st]]; sp = B.SPONT[st]; th = thr_for(st)
    out = []
    if bg or sp:
        t, i = A.run(net, bg, t_run=2000, spont_hz=sp, thr=th, **kw)
        per = np.bincount((t // 500).astype(int), minlength=4)[:4] / 0.5 / B.N
        out.append("bg Hz " + " ".join(f"{x:.2f}" for x in per))
    for name, key in tests.items():
        idx, rate = B.SENSES[key][1], B.SENSES[key][2]
        rate = np.asarray(rate, float) * g(st, key)
        t, i = A.run(net, bg + [(idx, rate)], t_run=500, spont_hz=sp, thr=th, **kw)
        r = np.bincount(i.astype(np.int64), minlength=B.N) / 0.5
        if name == "looming": out.append(f"loom GF={r[R['gf']].round().astype(int).tolist()} TTMn={r[R['ttmn']].round().astype(int).tolist()}")
        if name == "sugar": out.append(f"sugar MN9={int(r[R['mn9']].max())}")
        if name == "female": out.append(f"female pIP10={int(r[R['pip10']].max())} wingMN={int((r[R['wingmn']] > 5).sum())}")
        if name == "flicker": out.append(f"flicker visual>2Hz={int(((r > 2) & VIS).sum())}")
    print(f"{st:8s} " + " | ".join(out), flush=True)
