"""Is the detached crescent at the optic-lobe edge the lamina? Lateral position of optic-lobe layers (page frame, um)."""
import sys, json
import numpy as np
P = None
import gzip, base64
from pathlib import Path
live = Path(__file__).parent / "live"
meta = json.loads((live / "meta.json").read_text(encoding="utf-8"))
P = np.frombuffer(gzip.decompress(base64.b64decode((live / "neurons_pos.b64.txt").read_bytes())), np.float32).reshape(-1, 3)
TY = np.frombuffer(gzip.decompress(base64.b64decode((live / "neurons_type.b64.txt").read_bytes())), np.uint16)
types = meta["types"]
syn = np.frombuffer(gzip.decompress(base64.b64decode((live / "neuropil_pos.b64.txt").read_bytes())), np.float32).reshape(-1, 3)
def lat(ty):
    k = types.index(ty); m = TY == k; y = P[m, 1]
    return f"{ty:7s} n={m.sum():5d}  lateral |y| median {np.median(np.abs(y)):5.0f} um"
for ty in ["R1-R6", "L1", "L2", "L5", "C3", "T1", "Mi1", "Tm1", "T4a", "LC4", "LPLC2"]:
    print(lat(ty))
ay = np.abs(syn[:, 1]); brain = syn[:, 0] < meta["neckX"]
h, e = np.histogram(ay[brain], bins=np.arange(150, 420, 10))
print("synapse density vs lateral distance (brain), um:", " ".join(f"{int(a)}:{c}" for a, c in zip(e[:-1], h)))
