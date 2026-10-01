"""Swallowing in the awake (resting) state: is sugar clearly above the spontaneous MN9 level? Averaged over seeds."""
import sys

import numpy as np

sys.argv.append("--noop")
import build_male as B
import sim_adapt as A

net = B.load_network()
core = np.zeros(B.N, bool); core[B.adapt_idx()] = True
motor = np.isin(B.col("superclass").to_numpy(), ["cb_motor", "vnc_motor", "vnc_efferent"])
dA = np.where(core, B.ADAPT_DA, np.where(motor, 0.0, B.ADAPT_DA_ALL)).astype(np.float32)
kw = dict(adapt_mask=np.ones(B.N, bool), dA=dA, tau_a=B.ADAPT_TAU, w_syn=B.W_SYN)
R = B.READ
bg = [(i, r) for _, i, r in B.STATES["rest"]]
sugar = B.SENSES["sugar"][1]; bitter = B.SENSES["bitter"][1]
SP = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != "--noop" else 0.6


def mn9(stims, off, seeds=4):
    thr = np.zeros(B.N, np.float32); thr[R["mn9"]] = off
    out = []
    for s in range(seeds):
        _, i = A.run(net, bg + stims, t_run=500, spont_hz=SP, thr=thr, seed=s, **kw)
        out.append(np.isin(i, R["mn9"]).sum() / 2 / 0.5)
    return np.mean(out), np.std(out)


for off in (0.0, 3.0, 6.0):
    b = mn9([], off)
    for rate in (150.0, 250.0):
        su = mn9([(sugar, rate)], off)
        sb = mn9([(sugar, rate), (bitter, 150.0)], off)
        print(f"MN9 threshold +{off:.0f} mV, sugar {rate:.0f} Hz: baseline {b[0]:5.1f}±{b[1]:4.1f} | sugar {su[0]:5.1f}±{su[1]:4.1f} | "
              f"sugar+bitter {sb[0]:5.1f}±{sb[1]:4.1f} Hz (mean of both MN9)", flush=True)
