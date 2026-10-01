"""Share of neurons / connections recruited by each sense, for comparison with experiments (Kenyon cells: 5-10 % per odor)."""
import sys

import numpy as np

sys.argv.append("--noop")
import build_male as B
import sim_adapt as A

mode = "strict" if (B.UNCLEAR_SIGN == 0 and B.LN_INHIBITORY) else "broad"
net = B.load_network()
adapt = np.zeros(B.N, bool); adapt[B.adapt_idx()] = True
kw = dict(adapt_mask=adapt, dA=B.ADAPT_DA, tau_a=B.ADAPT_TAU, w_syn=B.W_SYN)
KC = B.by(**{"class": "Kenyon_Cell"}); PN = B.by(**{"class": "ALPN"})
outdeg = np.diff(net.W.indptr)
print(f"mode={mode}: {B.N:,} neurons, {net.W.nnz:,} connections, {len(KC)} Kenyon cells, {len(PN)} projection neurons")
for key, (label, idx, rate) in B.SENSES.items():
    t, i = A.run(net, [(idx, rate)], t_run=300, stim_ms=100, **kw)       # the page's 100 ms pulse
    fired = np.setdiff1d(np.unique(i), idx)
    conn = int(outdeg[fired].sum())
    kc = np.isin(KC, fired).mean() * 100; pn = np.isin(PN, fired).mean() * 100
    print(f"{key:9s} neurons {len(fired):6,} ({len(fired) / B.N * 100:4.2f}%)  connections used {conn:9,} ({conn / net.W.nnz * 100:4.2f}%)"
          f"  Kenyon cells {kc:4.1f}%  PNs {pn:4.1f}%", flush=True)
