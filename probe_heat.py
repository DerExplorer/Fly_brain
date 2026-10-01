import numpy as np
from flypoke import data as D, sim as S
net = D.build_network(); n = net.neurons
for key, sel in [("heat","cell_sub_class=heating"),("co2","cell_type=ORN_V")]:
    idx = net.select(sel)
    rec = S.run(net, [S.Stimulus(idx, 150.0)], S.Params(t_run=500.0), n_trials=1, seed=0)
    r = rec.rates(net.n); act = np.setdiff1d(np.flatnonzero(r >= 2), idx)
    print(key, n.iloc[act].cell_class.value_counts().head(6).to_dict())
    kc = act[n.iloc[act].cell_class.astype(str).str.startswith("Kenyon").to_numpy()]
    # first spike time per class
    first = {}
    for t, i in zip(rec.times, rec.ids):
        if i not in first: first[i] = t
    ft = np.array([first.get(i, np.nan) for i in kc])
    print("  KC first spike ms: min", np.nanmin(ft) if len(ft) else None, "median", np.nanmedian(ft) if len(ft) else None)
    # spikes over time (50ms bins) overall
    print("  spikes per 50ms:", np.bincount((rec.times // 50).astype(int), minlength=10).tolist())
