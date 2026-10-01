"""Decode the coarse levels of the MaleCNS synapse spatial index (neuroglancer precomputed annotations, sharded).

Synapses fill the neuropil, so a random sample of them shows the true shape of brain and nerve cord
(neuromere bulges, the oesophageal foramen, nerve roots) better than cell bodies, which sit in the rind.
Output: data/syn/points_nm.npy  (float32, n x 3, nm)
"""
import gzip
from pathlib import Path

import numpy as np

D = Path(__file__).resolve().parent / "data" / "syn"
VOX = 8.0   # nm per voxel (info: dimensions 8e-09 m)


def chunks(path: Path):
    b = path.read_bytes()
    start, end = np.frombuffer(b, "<u8", 2, 0)             # one minishard (minishard_bits = 0)
    base = 16                                              # shard index size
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
        geom = np.ndarray((count, 6), "<f4", data, 8, (rec, 4))   # line: pre point xyz, post point xyz (voxels)
        pts.append(geom[:, :3].copy())
pts = np.concatenate(pts) * VOX
np.save(D / "points_nm.npy", pts.astype(np.float32))
print(f"{len(pts):,} synapse sample points; range nm {pts.min(0).round()} .. {pts.max(0).round()}")
