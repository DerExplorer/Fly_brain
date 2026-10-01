"""Where does the self-sustaining activity in the MaleCNS network live?"""
import sys
import numpy as np
sys.argv.append("--noop")
import build_male as B
from flypoke import sim as S

net = B.load_network()
t = B.t
sugar = B.SENSES["sugar"][1]


def late(silence=None, stop_ms=None):
    # stimulus for the whole run; count spikes after 300 ms (loop = still busy)
    rec = S.run(net, [S.Stimulus(sugar, 150.0)], S.Params(t_run=600.0), n_trials=1, silence=silence, seed=0)
    m = rec.times > 300
    return rec.ids[m]


ids = late()
u, c = np.unique(ids, return_counts=True)
print("late spikes", len(ids), "neurons", len(u))
sub = t.iloc[u]
for colname in ("superclass", "class", "somaNeuromere"):
    print(colname, sub[colname].astype(str).value_counts().head(8).to_dict())
print("top types", sub.type.astype(str).value_counts().head(15).to_dict())
for name, mask in [
    ("vnc_intrinsic", B.by(superclass="vnc_intrinsic")),
    ("ascending", B.by(superclass="ascending_neuron")),
    ("descending", B.by(superclass="descending_neuron")),
    ("AL (ALPN+ALLN)", B.by(**{"class": ["ALPN", "ALLN"]})),
    ("Kenyon cells", B.by(**{"class": "Kenyon_Cell"})),
]:
    print(f"silence {name:16s} ({len(mask)}): late spikes {len(late(mask))}", flush=True)
