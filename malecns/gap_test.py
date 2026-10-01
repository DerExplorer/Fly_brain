"""Escape circuit with and without the GF electrical synapses: jump/flight-muscle rates and latency after the GF."""
import sys
import numpy as np
sys.argv.append("--noop")
import build_male as B, sim_adapt as A, gaps as G
net = B.load_network()
core = np.zeros(B.N, bool); core[B.adapt_idx()] = True
motor = np.isin(B.col("superclass").to_numpy(), ["cb_motor", "vnc_motor", "vnc_efferent"])
dA = np.where(core, B.ADAPT_DA, np.where(motor, 0.0, B.ADAPT_DA_ALL)).astype(np.float32)
kw = dict(adapt_mask=np.ones(B.N, bool), dA=dA, tau_a=B.ADAPT_TAU, w_syn=B.W_SYN)
R = B.READ
pairs = G.find(B)
PULSE = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != "--noop" else 10.0
gaps = (np.array([p for p, *_ in pairs]), np.array([q for _, q, *_ in pairs]), np.full(len(pairs), PULSE, np.float32))
psi = B.by_type("PSI"); dlm = B.by_type("DLMn a, b", "DLMn c-f")
loom = B.SENSES["looming"][1]
for name, gp in [("chemical only", None), (f"+ electrical ({PULSE} mV)", gaps)]:
    for stim_ms, rate in [(100, 100.0), (30, 60.0)]:
        t, i = A.run(net, [(loom, rate)], t_run=300, stim_ms=stim_ms, gaps=gp, **kw)
        first = lambda idx: (t[np.isin(i, idx)].min() if np.isin(i, idx).any() else np.nan)
        cnt = lambda idx: int(np.isin(i, idx).sum())
        print(f"{name:26s} looming {stim_ms:3d} ms @{rate:.0f}Hz: GF spikes {cnt(R['gf']):3d} first {first(R['gf']):6.1f} ms | "
              f"TTMn spikes {cnt(R['ttmn']):3d} first {first(R['ttmn']):6.1f} | PSI {cnt(psi):3d} first {first(psi):6.1f} | "
              f"DLMn spikes {cnt(dlm):3d} first {first(dlm):6.1f}", flush=True)
