"""Sample of MaleCNS synapse positions (coarse levels of the neuroglancer index) -> data/syn/points_nm.npy"""
import gzip
from pathlib import Path

import numpy as np

D = Path(__file__).resolve().parent / "data" / "syn"
VOX = 8.0   # nm


def chunks(path: Path):
    b = path.read_bytes()
    start, end = np.frombuffer(b, "<u8", 2, 0)
    base = 16   # size of the shard index
    idx = np.frombuffer(gzip.decompress(b[base + start: base + end]), "<u8").reshape(3, -1)
    offs = np.cumsum(idx[1]) + np.concatenate([[0], np.cumsum(idx[2])[:-1]])
    for o, n in zip(offs, idx[2]):
        yield gzip.decompress(b[base + int(o): base + int(o) + int(n)])


pts = []
for lvl in range(4):
    for data in chunks(D / f"level{lvl}.shard"):
        count = int(np.frombuffer(data, "<u8", 1, 0)[0])
        if not count:
            continue
        rec = (len(data) - 8 - 8 * count) // count
        geom = np.ndarray((count, 6), "<f4", data, 8, (rec, 4))   # pre xyz, post xyz
        pts.append(geom[:, :3].copy())
pts = np.concatenate(pts) * VOX
np.save(D / "points_nm.npy", pts.astype(np.float32))
print(f"{len(pts):,} synapse sample points; range nm {pts.min(0).round()} .. {pts.max(0).round()}")
