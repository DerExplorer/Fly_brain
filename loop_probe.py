"""Which neuron classes sustain the self-exciting loop after the CO2 stimulus stops?"""
import numpy as np, pandas as pd
from flypoke import data as D, sim as S
net = D.build_network(); n = net.neurons
co2 = net.select("cell_type=ORN_V")
# drive 100 ms, then keep simulating without input: emulate with silence trick -> run two phases manually
def spikes_after(silence=None, t_run=400.0):
    p = S.Params(t_run=t_run)
    # phase: stimulus whole trial but we look at the late window; loop presence = late activity with stim
    rec = S.run(net, [S.Stimulus(co2, 100.0)], p, n_trials=1, silence=silence, seed=0)
    late = rec.ids[rec.times > 200]
    return late
late = spikes_after()
cls = n.iloc[np.unique(late)].cell_class.value_counts().head(8)
print("baseline late spikes", len(late)); print(cls.to_string())
for name, sel in [("Kenyon cells", "cell_class=Kenyon_Cell"), ("ALLN", "cell_class=ALLN"),
                  ("ALPN", "cell_class=ALPN"), ("LHLN", "cell_class=LHLN")]:
    sil = net.select(sel)
    print(f"silence {name} ({len(sil)}): late spikes {len(spikes_after(sil))}")
# KC->KC recurrent weight
kc = net.select("cell_class=Kenyon_Cell"); W = net.W.tocsr()
sub = W[kc][:, kc]
print("KC->KC connections", sub.nnz, "sum syn", sub.sum(), "| KC total outgoing syn", W[kc].sum())
