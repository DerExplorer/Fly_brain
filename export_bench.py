import json, numpy as np
from flypoke import data as D
from senses import SENSES
net = D.build_network(); W = net.W.tocsr()
W.indptr.astype(np.int32).tofile("bench/indptr.bin")
W.indices.astype(np.int32).tofile("bench/indices.bin")
np.round(W.data).astype(np.int16).tofile("bench/w.bin")
json.dump({k: net.select(sel).tolist() for k, (_, sel, _) in SENSES.items()} | {"N": net.n}, open("bench/stim.json", "w"))
print("ok", net.n, W.nnz)
d = json.load(open("bench/stim.json"))
d["mn9"] = net.index_of([720575940660219265, 720575940618238523]).tolist()
d["gf"] = net.select("cell_type=DNp01").tolist()
d["kc"] = net.select("cell_class=Kenyon_Cell").tolist()
json.dump(d, open("bench/stim.json", "w"))
print("keys ok")
d = json.load(open("bench/stim.json"))
d["al"] = net.select("cell_class=ALPN|ALLN").tolist()
json.dump(d, open("bench/stim.json", "w"))
print("al ok", len(d["al"]))
