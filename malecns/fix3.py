"""Fixes: (1) right MN9 repaired by symmetry (in build_male), (2) motor neurons do not fatigue, (3) higher spontaneous activity.
usage: fix3.py <spont rest> <spont walk> <spont flight>
"""
import sys

import numpy as np

sys.argv.append("--noop")
import build_male as B
import sim_adapt as A

sp_rest, sp_walk, sp_flight, mn9_off = (float(x) for x in sys.argv[1:5])
SPONT = {"reaction": 0.0, "sleep": 0.05, "rest": sp_rest, "walk": sp_walk, "flight": sp_flight}
net = B.load_network()
core = np.zeros(B.N, bool); core[B.adapt_idx()] = True
motor = np.isin(B.col("superclass").to_numpy(), ["cb_motor", "vnc_motor", "vnc_efferent"])
dA = np.where(core, B.ADAPT_DA, np.where(motor, 0.0, B.ADAPT_DA_ALL)).astype(np.float32)
kw = dict(adapt_mask=np.ones(B.N, bool), dA=dA, tau_a=B.ADAPT_TAU, w_syn=B.W_SYN)
grp = np.array([B.group_of(s, c) for s, c in zip(B.col("superclass"), B.col("class"))])
VIS = grp == B.GID["visual"]
R = B.READ
KC = B.by(**{"class": "Kenyon_Cell"})
GATE = np.concatenate([R["mn9"], R["ttmn"], R["pip10"], R["dpr1"]])


def thr_for(st):
    t = np.zeros(B.N, np.float32); m = B.STATE_THR.get(st, {})
    t[:] += m.get("all", 0); t[VIS] += m.get("visual", 0); t[GATE] += 1e6 if m.get("gate") else 0
    t[R["mn9"]] += mn9_off
    return t


def gain(st, key):
    g = B.STATE_GAIN.get(st, {}); return g.get(key, g.get("*", 1.0))


iv = lambda r, k: r[R[k]].round().astype(int).tolist()
for st in ["reaction", "sleep", "rest", "walk", "flight"]:
    bg = [(i, r) for _, i, r in B.STATES[st]]; sp = SPONT[st]; th = thr_for(st); out = []
    if bg or sp:
        t, i = A.run(net, bg, t_run=2000, spont_hz=sp, thr=th, **kw)
        r = np.bincount(i.astype(np.int64), minlength=B.N) / 2.0
        per = np.bincount((t // 500).astype(int), minlength=4)[:4] / 0.5 / B.N
        out.append(f"bg {' '.join(f'{x:.2f}' for x in per)} Hz, {(r >= 1).mean() * 100:.0f}% >=1Hz; baseline GF={iv(r, 'gf')} TTMn={iv(r, 'ttmn')} "
                   f"MN9={iv(r, 'mn9')} pIP10={iv(r, 'pip10')}")
    def stim(key, ms=500):
        idx, rate = B.SENSES[key][1], np.asarray(B.SENSES[key][2], float) * gain(st, key)
        t, i = A.run(net, bg + [(idx, rate)], t_run=ms, spont_hz=sp, thr=th, **kw)
        return np.bincount(i.astype(np.int64), minlength=B.N) / (ms / 1000), i
    r, _ = stim("sugar"); out.append(f"sugar MN9={iv(r, 'mn9')}")
    if st in ("reaction", "rest"):
        idx = np.concatenate([B.SENSES["sugar"][1], B.SENSES["bitter"][1]])
        t, i = A.run(net, bg + [(idx, 150.0)], t_run=500, spont_hz=sp, thr=th, **kw)
        out.append(f"sugar+bitter MN9={iv(np.bincount(i.astype(np.int64), minlength=B.N) / 0.5, 'mn9')}")
    r, _ = stim("looming"); out.append(f"loom GF={iv(r, 'gf')} TTMn={iv(r, 'ttmn')}")
    r, _ = stim("female"); out.append(f"female pIP10={iv(r, 'pip10')}")
    if st == "reaction":
        idx, rate = B.SENSES["fruit"][1], B.SENSES["fruit"][2]
        t, i = A.run(net, [(idx, rate)], t_run=300, stim_ms=100, **kw)
        out.append(f"vinegar KC {np.isin(KC, np.unique(i)).mean() * 100:.1f}%")
    print(f"{st:8s} " + " | ".join(out), flush=True)
