"""Build the data files for the MaleCNS live page (malecns/live/).

    PYTHONPATH=../../flypoke/src uv run --no-project --with pandas --with pyarrow --with scipy \
        --with fast-simplification python build_male.py
"""
from __future__ import annotations

import base64
import gzip
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

from flypoke import data as D
import meshes as MS
import skeletons as SK

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = HERE / "live"

MIN_SYN = 5
# MaleCNS reports ~2x more synapses per connection than FlyWire, the dataset the Shiu et al. weight was fit on
W_SYN = 0.275 / 1.45
ADAPT_DA, ADAPT_TAU = 16.0, 300.0   # strong adaptation: antennal lobe and ascending neurons
ADAPT_DA_ALL = 1.0                  # mild adaptation everywhere else
INHIBITORY = {"gaba", "glutamate", "histamine"}
UNCLEAR_SIGN = float(os.environ.get("UNCLEAR_SIGN", "1"))
LN_INHIBITORY = os.environ.get("LN_INHIBITORY", "0") == "1"
KEY_STIM, KEY_DOWN = 15, 55   # neurons drawn as meshes per sense: stimulated, downstream
EARLY_MS = 150.0

ann = pd.read_feather(DATA / "body-annotations-male-cns-v1.0-minconf-0.5.feather")
t = ann[ann.status == "Traced"].sort_values("bodyId").reset_index(drop=True)
nt = pd.read_feather(DATA / "body-neurotransmitters-male-cns-v1.0.feather", columns=["body", "consensus_nt"])
t["nt"] = t.bodyId.map(nt.set_index("body").consensus_nt).fillna("").astype(str).str.lower()
N = len(t)
col = lambda c: t[c].astype("string").fillna("")


def by_type(*types):
    return np.flatnonzero(col("type").isin(types).to_numpy())


def by_prefix(*prefixes, exclude=()):
    ty = col("type")
    m = np.zeros(N, bool)
    for p in prefixes:
        m |= ty.str.startswith(p).to_numpy()
    for x in exclude:
        m &= (ty != x).to_numpy()
    return np.flatnonzero(m)


def by(**kw):
    m = np.ones(N, bool)
    for c, vals in kw.items():
        vals = vals if isinstance(vals, (list, tuple, set)) else [vals]
        m &= col(c).isin(vals).to_numpy()
    return np.flatnonzero(m)


def _side(s):
    return np.flatnonzero((col("somaSide") == s).to_numpy())


def _patch_of(types, side, n, seed=0):
    """n neighbouring neurons on one side: a spot in the visual field."""
    idx = np.intersect1d(by_type(*types), _side(side))
    pos = np.stack([np.asarray(p, float) if p is not None else np.full(3, np.nan) for p in t.somaLocation.to_numpy()[idx]])
    ok = ~np.isnan(pos[:, 0])
    idx, pos = idx[ok], pos[ok]
    c = pos[np.random.default_rng(seed).integers(len(idx))]
    return idx[np.argsort(((pos - c) ** 2).sum(1))[:n]]


def _multi(*parts):
    idx = np.concatenate([p[0] for p in parts])
    rate = np.concatenate([np.full(len(p[0]), p[1]) for p in parts])
    _, first = np.unique(idx, return_index=True)
    return idx[np.sort(first)], rate[np.sort(first)]


_t45 = ["T4a", "T4b", "T4c", "T4d", "T5a", "T5b", "T5c", "T5d"]
_lc_small = np.intersect1d(by_type("LC11", "LC18"), _side("L"))
_lc_female = np.intersect1d(by_type("LC10a", "LC10b", "LC10c", "LC10d", "LC11", "LC18"), _side("L"))
_ppk_foreleg = np.flatnonzero((col("receptorType").isin(["putative_ppk23", "putative_ppk25"])
                               & (col("entryNerve") == "ProLN")).to_numpy())

# label, neurons, rate in Hz
SENSES = {
    "sugar": ("Sugar", by_type("LB3b", "LB3c"), 200.0),
    "bitter": ("Bitter", by_type("LB1a", "LB1b", "LB1c", "LB1d"), 150.0),
    # apple-cider vinegar glomeruli (Semmelhack & Wang 2009)
    "fruit": ("Food odor (vinegar)", by_type("ORN_DM1", "ORN_DM2", "ORN_DM4", "ORN_DP1m", "ORN_VM2", "ORN_VA2"), 150.0),
    "co2": ("Danger: CO₂", by_type("ORN_V"), 100.0),
    "looming": ("Danger: looming shadow", by_type("LPLC2", "LC4"), 100.0),
    "touch": ("Head touch", by_prefix("BM", exclude=("BM_Taste",)), 100.0),
    "sound": ("Sound (song)", by_prefix("JO-A", "JO-B"), 100.0),
    "heat": ("Danger: heat", by_type("TRN_VP2"), 150.0),
    "courtship": ("Courtship drive (P1)", np.intersect1d(by_prefix("pC1"), by(dimorphism="male-specific")), 60.0),
    "flicker": ("Vision: light flicker", by_type("L1", "L2", "L3"), 30.0),
    "object": ("Vision: moving object (left)", *_multi((_patch_of(_t45, "L", 600), 100.0), (_lc_small, 60.0))),
    "female": ("Female nearby (sight + touch)", *_multi((_lc_female, 100.0), (_ppk_foreleg, 150.0))),
}

rng = np.random.default_rng(0)
_legs = by(**{"class": "mechanosensory_proprioceptive", "subclass": ["chordotonal organ", "leg", "campaniform sensilla", "hair plate"]})
_lam = by_type("L1", "L2", "L3")
_t4a = by_type("T4a", "T5a")
_t4o = by_type("T4b", "T4c", "T4d", "T5b", "T5c", "T5d")

# sensory background of each brain state
STATES = {
    "reaction": [],
    "sleep": [],
    "rest": [("leg load sensors", _legs, 6.0)],
    "walk": [("leg joint and load sensors", _legs, 20.0), ("slow optic flow: lamina L1-L3", _lam, 4.0),
             ("slow optic flow: front-to-back motion detectors T4a/T5a", _t4a, 6.0)],
    "flight": [("optic flow: lamina L1-L3", _lam, 10.0), ("optic flow: front-to-back motion detectors T4a/T5a", _t4a, 12.0),
               ("other motion directions T4/T5 b-d", _t4o, 3.0), ("wind on the antennae (JO-C/E)", by_prefix("JO-C", "JO-E"), 15.0),
               ("haltere sensors", by(**{"class": "mechanosensory_proprioceptive", "subclass": "haltere"}), 30.0),
               ("wing sensors", by(**{"class": "mechanosensory_proprioceptive", "subclass": "wing"}), 20.0)],
}
SPONT = {"reaction": 0.0, "sleep": 0.05, "rest": 0.6, "walk": 1.0, "flight": 1.4}   # Hz per neuron
# stimulus gain and threshold shifts (mV); "gate" switches off jumping, swallowing and song
STATE_GAIN = {"sleep": {"*": 0.6}, "flight": {"sugar": 0.3, "bitter": 0.3, "female": 0.5}}
STATE_THR = {"sleep": {"all": 1.5}, "walk": {"visual": -0.4}, "flight": {"visual": -1.0, "gate": 1e6}}

READ = {
    "gf": by_type("DNp01"), "ttmn": by_type("TTMn"), "mn9": by_type("MN9"), "pip10": by_type("pIP10"),
    "dpr1": by_type("dPR1"), "wingmn": by(superclass="vnc_motor", subclass="wm"),
    "legmn": by(superclass="vnc_motor", subclass=["fl", "ml", "hl"]),
}

GROUPS = [
    ("sensory", "Sensory inputs"), ("al", "Antennal lobe (smell)"), ("mb", "Mushroom bodies (memory)"),
    ("cx", "Central complex (navigation)"), ("visual", "Visual system"), ("central", "Other brain"),
    ("descending", "Descending: brain → body"), ("ascending", "Ascending: body → brain"),
    ("vnc", "Nerve cord interneurons"), ("motor", "Motor neurons"),
]
GID = {k: i for i, (k, _) in enumerate(GROUPS)}


def group_of(sc: str, cl: str) -> int:
    if sc in ("cb_sensory", "vnc_sensory", "sensory_ascending"):
        return GID["sensory"]
    if cl.startswith("AL"):
        return GID["al"]
    if cl in ("Kenyon_Cell", "MBON", "DAN", "MBIN"):
        return GID["mb"]
    if cl == "CX":
        return GID["cx"]
    if sc in ("ol_intrinsic", "ol_sensory", "visual_projection", "visual_centrifugal"):
        return GID["visual"]
    if sc == "descending_neuron":
        return GID["descending"]
    if sc == "ascending_neuron":
        return GID["ascending"]
    if sc == "vnc_intrinsic":
        return GID["vnc"]
    if sc in ("cb_motor", "vnc_motor", "vnc_efferent"):
        return GID["motor"]
    return GID["central"]


def adapt_idx():
    return np.union1d(by(**{"class": ["ALPN", "ALLN"]}), by(superclass="ascending_neuron"))


def mirror_partner() -> np.ndarray:
    """Same type on the opposite side, matched by order."""
    partner = np.arange(N)
    df = pd.DataFrame({"i": np.arange(N), "ty": col("type").to_numpy(), "side": col("somaSide").to_numpy()})
    df = df[(df.ty != "") & df.side.isin(["L", "R"])]
    for _, g in df.groupby("ty"):
        left, right = g[g.side == "L"].i.to_numpy(), g[g.side == "R"].i.to_numpy()
        if len(left) and len(right):
            partner[left] = right[np.arange(len(left)) % len(right)]
            partner[right] = left[np.arange(len(right)) % len(left)]
    return partner


def repair_by_symmetry(W):
    """The right MN9 is only partly traced (25 inputs vs 92), so it gets the mirrored inputs of the left one."""
    side = col("somaSide").to_numpy()
    mn9 = READ["mn9"]
    good, poor = mn9[side[mn9] == "L"][0], mn9[side[mn9] == "R"][0]
    partner = mirror_partner()
    C = W.tocoo()
    src = W.tocsc()[:, good]
    keep = C.col != poor
    rows = np.concatenate([C.row[keep], partner[src.indices]])
    cols = np.concatenate([C.col[keep], np.full(src.nnz, poor)])
    data = np.concatenate([C.data[keep], src.data])
    W2 = sp.csr_matrix((data, (rows, cols)), shape=W.shape, dtype=np.float32)
    W2.sum_duplicates()
    return W2


def load_network() -> D.Network:
    t0 = time.time()
    cache = DATA / "cache" / f"counts_traced_min{MIN_SYN}.npz"
    if cache.exists():
        W = sp.load_npz(cache).tocsr()
    else:
        import pyarrow as pa
        idx = pd.Index(t.bodyId.to_numpy())
        parts = []
        with pa.memory_map(str(DATA / "connectome-weights.feather")) as src:
            rd = pa.ipc.open_file(src)
            for b in range(rd.num_record_batches):
                rb = rd.get_batch(b)
                pre = idx.get_indexer(rb.column("body_pre").to_numpy())
                post = idx.get_indexer(rb.column("body_post").to_numpy())
                w = rb.column("weight").to_numpy()
                keep = (pre >= 0) & (post >= 0) & (w > 0)
                parts.append((pre[keep].astype(np.int32), post[keep].astype(np.int32), w[keep].astype(np.float32)))
        pre, post, w = (np.concatenate(x) for x in zip(*parts))
        del parts
        W = sp.csr_matrix((w, (pre, post)), shape=(N, N), dtype=np.float32)
        W.sum_duplicates()
        W.data[W.data < MIN_SYN] = 0
        W.eliminate_zeros()
        cache.parent.mkdir(exist_ok=True)
        sp.save_npz(cache, W)
    W = repair_by_symmetry(W)
    sign = np.where(t.nt.isin(INHIBITORY), -1.0, 1.0).astype(np.float32)
    sign[(t.nt == "unclear").to_numpy()] = UNCLEAR_SIGN
    if LN_INHIBITORY:
        sign[(col("class") == "ALLN").to_numpy()] = -1.0
    W = (sp.diags(sign) @ W).tocsr()
    neurons = pd.DataFrame({"root_id": t.bodyId.to_numpy(np.int64), "type": col("type")})
    print(f"network: {N:,} neurons, {W.nnz:,} connections ({time.time() - t0:.0f}s)", flush=True)
    return D.Network(neurons, W, MIN_SYN)


ADAPT = None


def rates(net, stims, ms=500.0):
    import sim_adapt as A
    dA = np.where(ADAPT, ADAPT_DA, ADAPT_DA_ALL).astype(np.float32)
    _, ids = A.run(net, [(np.asarray(i), r) for i, r in stims], t_run=ms, adapt_mask=np.ones(N, bool),
                   dA=dA, tau_a=ADAPT_TAU, w_syn=W_SYN)
    return np.bincount(ids.astype(np.int64), minlength=net.n) / (ms / 1000)


def write_b64(name: str, arr: np.ndarray) -> int:
    data = base64.b64encode(gzip.compress(np.ascontiguousarray(arr).tobytes(), 6))
    (OUT / name).write_bytes(data)
    return len(data)


def main():
    global ADAPT
    net = load_network()
    ADAPT = np.zeros(N, bool)
    ADAPT[adapt_idx()] = True
    OUT.mkdir(exist_ok=True)

    # soma position if known, otherwise the skeleton centroid
    pos = np.full((N, 3), np.nan)
    for c in ("somaLocation", "tosomaLocation"):
        has = t[c].notna().to_numpy() & np.isnan(pos[:, 0])
        pos[has] = np.stack(t.loc[has, c].to_numpy()).astype(float) * 8.0
    need = np.flatnonzero(np.isnan(pos[:, 0]))
    sk = SK.fetch_many(t.bodyId.to_numpy()[need], label="position skeletons")
    for i in need:
        s = sk.get(int(t.bodyId[i]))
        if s is not None:
            pos[i] = s[0].mean(0)

    # anatomical frame in um: x anterior -> posterior, y towards the fly's right, z ventral -> dorsal
    ok = ~np.isnan(pos[:, 0])
    lo, hi = np.nanpercentile(pos[ok], 0.5, 0), np.nanpercentile(pos[ok], 99.5, 0)
    center = (lo + hi) / 2
    ap = int(np.argmax(hi - lo))
    side = col("somaSide").to_numpy()
    dL, dR = np.nanmean(pos[side == "L"], 0), np.nanmean(pos[side == "R"], 0)
    rest = [a for a in range(3) if a != ap]
    lr = max(rest, key=lambda a: abs(dL[a] - dR[a]))
    dv = next(a for a in rest if a != lr)
    s_ap = -np.sign(np.nanmean(pos[READ["gf"], ap]) - center[ap]) or 1.0
    s_lr = -np.sign(dL[lr] - dR[lr]) or -1.0
    kc, gng = by(**{"class": "Kenyon_Cell"}), by_prefix("GNG")
    s_dv = np.sign(np.nanmean(pos[kc, dv]) - np.nanmean(pos[gng, dv])) or 1.0
    M = np.zeros((3, 3))
    M[0, ap], M[1, lr], M[2, dv] = s_ap, s_lr, s_dv
    assert np.linalg.det(M) > 0, "axis frame would mirror the fly"

    def tf(v):
        v = (np.asarray(v, float) - center) / 1000.0
        return np.stack([v[:, ap] * s_ap, v[:, lr] * s_lr, v[:, dv] * s_dv], 1).astype(np.float32)

    P = tf(np.nan_to_num(pos, nan=0.0))
    P[~ok] = 0
    sc = col("superclass").to_numpy()
    vnc = np.flatnonzero(np.isin(sc, ["vnc_intrinsic", "vnc_sensory", "vnc_motor", "vnc_efferent",
                                      "ascending_neuron", "sensory_ascending"]))
    neck_x = float((np.percentile(P[np.isin(sc, ["cb_intrinsic", "ol_intrinsic"]), 0], 99) + np.percentile(P[vnc, 0], 2)) / 2)

    sizes = {}
    W = net.W
    sizes["net_indptr.b64.txt"] = write_b64("net_indptr.b64.txt", W.indptr.astype(np.int32))
    ind = W.indices.astype(np.int32)
    half = len(ind) // 2   # two files, each under 16 MB
    sizes["net_indices1.b64.txt"] = write_b64("net_indices1.b64.txt", ind[:half])
    sizes["net_indices2.b64.txt"] = write_b64("net_indices2.b64.txt", ind[half:])
    sizes["net_w.b64.txt"] = write_b64("net_w.b64.txt", np.round(W.data).astype(np.int16))
    sizes["neurons_pos.b64.txt"] = write_b64("neurons_pos.b64.txt", P)
    sizes["neuropil_pos.b64.txt"] = write_b64("neuropil_pos.b64.txt", tf(np.load(DATA / "syn" / "points_nm.npy")))

    def enc(series):
        vals = sorted(v for v in series.unique() if v)
        ix = {v: k + 1 for k, v in enumerate(vals)}
        return [""] + vals, series.map(lambda v: ix.get(v, 0)).to_numpy(np.uint16)

    types, type_id = enc(col("type"))
    classes, class_id = enc(col("class"))
    supers, super_id = enc(col("superclass"))
    nts = ["", "acetylcholine", "gaba", "glutamate", "dopamine", "serotonin", "octopamine", "histamine"]
    nt_id = t.nt.map(lambda v: nts.index(v) if v in nts else 0).to_numpy(np.uint8)
    side_id = col("somaSide").map({"L": 1, "R": 2, "M": 3}).fillna(0).to_numpy(np.uint8)
    grp = np.array([group_of(s, c) for s, c in zip(col("superclass"), col("class"))], np.uint8)
    dimo = col("dimorphism").map(lambda v: 1 if v == "male-specific" else 2 if "dimorphic" in v else 0).to_numpy(np.uint8)
    sizes["neurons_type.b64.txt"] = write_b64("neurons_type.b64.txt", type_id)
    sizes["neurons_class.b64.txt"] = write_b64("neurons_class.b64.txt", class_id)
    sizes["neurons_small.b64.txt"] = write_b64("neurons_small.b64.txt", np.stack([super_id.astype(np.uint8), nt_id, side_id, grp, dimo], 1))
    sizes["neurons_root.b64.txt"] = write_b64("neurons_root.b64.txt", t.bodyId.to_numpy(np.int64))

    keys = set()
    for v in READ.values():
        keys |= set(int(i) for i in v[:40])
    for key, (_, idx, rate) in SENSES.items():
        r = rates(net, [(idx, rate)], ms=EARLY_MS)
        r[idx] = 0
        down = [int(i) for i in np.argsort(-r)[:KEY_DOWN] if r[i] > 0]
        st = idx if len(idx) <= KEY_STIM else rng.choice(idx, KEY_STIM, replace=False)
        keys |= set(int(i) for i in st) | set(down)
    for streams in STATES.values():
        for _, idx, _ in streams:
            keys |= set(int(i) for i in (idx if len(idx) <= 15 else rng.choice(idx, 15, replace=False)))
    keys = sorted(keys)
    ms = MS.fetch_many(t.bodyId.to_numpy()[keys])
    kept, vc, fc, V, F = [], [], [], [], []
    for i in keys:
        m = ms.get(int(t.bodyId[i]))
        if m is None or len(m[0]) > 65535:
            continue
        kept.append(i); vc.append(len(m[0])); fc.append(len(m[1]))
        V.append(np.round(tf(m[0]) * 20).astype(np.int16)); F.append(m[1].astype(np.uint16))
    sizes["mesh_verts.b64.txt"] = write_b64("mesh_verts.b64.txt", np.concatenate(V))
    sizes["mesh_faces.b64.txt"] = write_b64("mesh_faces.b64.txt", np.concatenate(F))

    import gaps as G
    gaps = [dict(pre=p, post=q, pulse=10.0, pos=[float(x) for x in tf(c[None])[0]], gap_um=round(d / 1000, 2), label=lab)
            for p, q, c, d, lab in G.find(sys.modules[__name__])]

    # "realistic transmitter rules" option of the page
    alln = (col("class") == "ALLN").to_numpy()
    strict_neg = np.flatnonzero(alln & ~t.nt.isin(INHIBITORY).to_numpy())
    strict_zero = np.flatnonzero((t.nt == "unclear").to_numpy() & ~alln)

    meta = dict(
        N=N, nnz=int(W.nnz), types=types, classes=classes, supers=supers, nts=nts,
        groups=[dict(key=k, label=l) for k, l in GROUPS],
        senses={k: dict(label=l, rate=float(np.max(r)), idx=[int(i) for i in idx],
                        **({"rates": [float(x) for x in r]} if np.ndim(r) else {})) for k, (l, idx, r) in SENSES.items()},
        dAall=ADAPT_DA_ALL,
        gaps=gaps,
        noAdapt=[int(i) for i in np.flatnonzero(np.isin(sc, ["cb_motor", "vnc_motor", "vnc_efferent"]))],
        states={k: [dict(label=l, rate=r, idx=[int(i) for i in idx]) for l, idx, r in v] for k, v in STATES.items()},
        read={k: [int(i) for i in v] for k, v in READ.items()},
        al=[int(i) for i in adapt_idx()], wsyn=W_SYN, dA=ADAPT_DA, tauA=ADAPT_TAU,
        mesh=dict(keys=kept, vcount=vc, fcount=fc, scale=1 / 20),
        vnc=[int(i) for i in vnc], neckX=neck_x,
        spont=SPONT, stateGain=STATE_GAIN, stateThr=STATE_THR,
        strict=dict(zero=[int(i) for i in strict_zero], neg=[int(i) for i in strict_neg]),
        files=sizes,
    )
    (OUT / "meta.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    print(f"total {sum(sizes.values()) / 1e6:.1f} MB, {len(kept)} meshes", flush=True)


if __name__ == "__main__":
    main()
