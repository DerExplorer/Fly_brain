"""Known electrical synapses (ShakB gap junctions) of the giant-fibre escape circuit, which the EM connectome cannot see.

GF (DNp01) -> TTMn (jump muscle motor neuron) and GF -> PSI (drives the DLM flight-muscle motor neurons) are
rectifying electrical synapses that transmit GF spikes 1:1 with sub-millisecond latency (Allen et al. 2006; Phelan et al. 2008).
Partners on each side and the contact point are found geometrically: the closest approach of the two neuron surfaces.
"""
import numpy as np
from scipy.spatial import cKDTree

import meshes as MS

PAIRS = [("DNp01", "TTMn", "Electrical synapse: escape command → jump motor neuron (ShakB gap junction)"),
         ("DNp01", "PSI", "Electrical synapse: escape command → PSI → flight-muscle motor neurons (ShakB gap junction)")]


def find(B):
    """Return [(pre_idx, post_idx, contact_nm(3,), distance_nm, label)], one per GF and partner type."""
    out = []
    for pre_t, post_t, label in PAIRS:
        pres, posts = B.by_type(pre_t), B.by_type(post_t)
        mesh = {i: MS.fetch_one(int(B.t.bodyId[i])) for i in np.concatenate([pres, posts])}
        for p in pres:
            vp = mesh[p][0]
            best = None
            for q in posts:
                vq = mesh[q][0]
                d, j = cKDTree(vq).query(vp)
                k = int(np.argmin(d))
                if best is None or d[k] < best[2]:
                    best = (q, (vp[k] + vq[j[k]]) / 2, float(d[k]))
            out.append((int(p), int(best[0]), best[1], best[2], label))
    return out


if __name__ == "__main__":
    import sys
    sys.argv.append("--noop")
    import build_male as B
    for p, q, c, d, label in find(B):
        print(f"{B.t.instance[p]:14s} -> {B.t.instance[q]:10s} closest approach {d / 1000:5.2f} um at {np.round(c / 1000).astype(int)} um  ({label})")
