"""Tune the 'realistic' model: strict transmitter rules, natural multi-glomerular odors, spontaneous activity.

Targets from experiments: an odor activates ~5-10 % of Kenyon cells (Honegger et al. 2011) and a handful of
the ~50 antennal-lobe glomeruli; sugar -> MN9, looming -> giant fiber -> TTMn must survive.
Run with UNCLEAR_SIGN=0 LN_INHIBITORY=1.
"""
import sys

import numpy as np

sys.argv.append("--noop")
import build_male as B
import sim_adapt as A

net = B.load_network()
adapt = np.zeros(B.N, bool); adapt[B.adapt_idx()] = True
KC = B.by(**{"class": "Kenyon_Cell"}); PN = B.by(**{"class": "ALPN"})
VINEGAR = B.by_type("ORN_DM1", "ORN_DM2", "ORN_DM4", "ORN_DP1m", "ORN_VM2", "ORN_VA2")   # apple-cider vinegar (Semmelhack & Wang 2009)
BANANA = B.by_type("ORN_DM2", "ORN_DM3", "ORN_DL1", "ORN_VA3", "ORN_VM3", "ORN_DC1")     # fruity esters (isoamyl acetate-like)


def run(stims, ms=300, stim_ms=100, w=B.W_SYN, spont=0.0):
    return A.run(net, stims, t_run=ms, stim_ms=stim_ms, adapt_mask=adapt, dA=B.ADAPT_DA, tau_a=B.ADAPT_TAU, w_syn=w, spont_hz=spont)


mode = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != "--noop" else "odor"
if mode == "odor":
    for name, idx in [("vinegar", VINEGAR), ("banana", BANANA), ("fruit DM1+DM4", B.SENSES["fruit"][1])]:
        for rate in (60.0, 100.0, 150.0):
            t, i = run([(idx, rate)])
            f = np.unique(i)
            print(f"{name:14s} ORNs={len(idx):3d} rate={rate:5.0f}  KC {np.isin(KC, f).mean() * 100:4.1f}%  PN {np.isin(PN, f).mean() * 100:4.1f}%  "
                  f"total {len(np.setdiff1d(f, idx)):5d}", flush=True)

if mode == "tune":
    R = B.READ
    hz = lambda i, idx, ms: [int(A.hz(i, [x], ms)) for x in idx[:2]]
    for div in (1.6, 1.45, 1.3):
        w = 0.275 / div
        t, i = run([(VINEGAR, 150.0)], w=w); f = np.unique(i); kc = np.isin(KC, f).mean() * 100; pn = np.isin(PN, f).mean() * 100
        t, i = run([(B.by_type("LB3b", "LB3c"), 150.0)], ms=500, stim_ms=500, w=w); mn9 = hz(i, R["mn9"], 500)
        t, i = run([(B.SENSES["looming"][1], 100.0)], ms=500, stim_ms=500, w=w); gf = hz(i, R["gf"], 500); tt = hz(i, R["ttmn"], 500)
        t, i = run([(VINEGAR, 150.0)], ms=600, stim_ms=100, w=w); tail = int((t > 450).sum())
        print(f"w/{div}: vinegar KC {kc:4.1f}% PN {pn:4.1f}% | sugar MN9={mn9} | looming GF={gf} TTMn={tt} | tail {tail}", flush=True)
if mode == "spont":
    div = float(sys.argv[2]); w = 0.275 / div
    R = B.READ
    for sp in [float(x) for x in sys.argv[3].split(",")]:
        t, i = run([], ms=1000, stim_ms=0, w=w, spont=sp)
        r = np.bincount(i.astype(np.int64), minlength=B.N) / 1.0
        evoked = len(i) - int(sp * B.N)
        grp = np.array([B.group_of(a, c) for a, c in zip(B.col("superclass"), B.col("class"))])
        busy = {k: round(float((r[grp == g] >= 1).mean() * 100), 1) for g, (k, _) in enumerate(B.GROUPS)}
        print(f"spont {sp} Hz: mean rate {r.mean():.2f} Hz, neurons firing >=1 Hz {(r >= 1).mean() * 100:.1f}%, network-evoked spikes {evoked:,} | "
              f"GF={r[R['gf']].round().tolist()} TTMn={r[R['ttmn']].round().tolist()} MN9={r[R['mn9']].round().tolist()} pIP10={r[R['pip10']].round().tolist()}"
              f"\n   by region (% >=1 Hz): {busy}", flush=True)
