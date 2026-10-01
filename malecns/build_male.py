"""Build data for the live MaleCNS (male brain + ventral nerve cord) simulation page.

Run from the malecns folder:
    PYTHONPATH=../../flypoke/src uv run --no-project --with pandas --with pyarrow --with scipy --with rich \
        python build_male.py [--check]
--check only runs the validation simulations (no skeleton download, no output files).
"""
from __future__ import annotations

import base64
import gzip
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp

from flypoke import data as D
from flypoke import sim as S
import meshes as MS
import skeletons as SK

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = HERE / "live"
MIN_SYN = 5
# MaleCNS detects ~1.96x more synapses than FlyWire for matched cell types (calibrate.py), so the per-synapse
# weight of Shiu et al. (0.275 mV, tuned on FlyWire) is scaled down; 1.6 keeps sugar->MN9 while removing runaway loops.
W_SYN = 0.275 / 1.45   # realistic.py: with the realistic rules, vinegar -> 5.4 % Kenyon cells (exp. 5-10 %)
ADAPT_DA, ADAPT_TAU = 16.0, 300.0   # spike-frequency adaptation in antennal-lobe and ascending neurons (tune3.py)
ADAPT_DA_ALL = 1.0   # mild adaptation in every other neuron: stable awake background, pulses end in ~10-60 ms (stability.py)
INHIBITORY = {"gaba", "glutamate", "histamine"}
import os
UNCLEAR_SIGN = float(os.environ.get("UNCLEAR_SIGN", "1"))   # "unclear" transmitter counted excitatory, as in Shiu et al.
LN_INHIBITORY = os.environ.get("LN_INHIBITORY", "0") == "1"  # stricter rules are an in-page switch instead (meta.strict)
KEY_STIM = 15          # sensory neurons per sense drawn as 3D surfaces
KEY_DOWN = 55          # most active downstream neurons per sense
EARLY_MS = 150.0

# ---------------------------------------------------------------- neurons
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


# key -> (label, indices, Poisson rate Hz)
SENSES = {
    "sugar": ("Sugar", by_type("LB3b", "LB3c"), 200.0),   # strong sucrose; mn9_tune.py: MN9 ~40-50 Hz vs ~7 Hz awake background
    "bitter": ("Bitter", by_type("LB1a", "LB1b", "LB1c", "LB1d"), 150.0),
    # a real odor excites several glomeruli: apple-cider vinegar ~ DM1, DM2, DM4, DP1m, VM2, VA2 (Semmelhack & Wang 2009)
    "fruit": ("Food odor (vinegar)", by_type("ORN_DM1", "ORN_DM2", "ORN_DM4", "ORN_DP1m", "ORN_VM2", "ORN_VA2"), 150.0),
    "co2": ("Danger: CO₂", by_type("ORN_V"), 100.0),
    "looming": ("Danger: looming shadow", by_type("LPLC2", "LC4"), 100.0),
    "touch": ("Head touch", by_prefix("BM", exclude=("BM_Taste",)), 100.0),
    "sound": ("Sound (song)", by_prefix("JO-A", "JO-B"), 100.0),
    "heat": ("Danger: heat", by_type("TRN_VP2"), 150.0),
    "courtship": ("Courtship drive (P1)", np.intersect1d(by_prefix("pC1"), by(dimorphism="male-specific")), 60.0),
}
# vision and the female: several neuron groups at once (per-neuron rates) -- new_senses*.py
_side = lambda s: np.flatnonzero((col("somaSide") == s).to_numpy())


def _patch_of(types, side, n, seed=0):
    idx = np.intersect1d(by_type(*types), _side(side))
    pos = np.stack([np.asarray(p, float) if p is not None else np.full(3, np.nan) for p in t.somaLocation.to_numpy()[idx]])
    ok = ~np.isnan(pos[:, 0]); idx, pos = idx[ok], pos[ok]
    c = pos[np.random.default_rng(seed).integers(len(idx))]
    return idx[np.argsort(((pos - c) ** 2).sum(1))[:n]]


def _multi(*parts):
    idx = np.concatenate([p[0] for p in parts]); rate = np.concatenate([np.full(len(p[0]), p[1]) for p in parts])
    _, first = np.unique(idx, return_index=True)
    return idx[np.sort(first)], rate[np.sort(first)]


_t45 = ["T4a", "T4b", "T4c", "T4d", "T5a", "T5b", "T5c", "T5d"]
_lc_small = np.intersect1d(by_type("LC11", "LC18"), _side("L"))
_lc_female = np.intersect1d(by_type("LC10a", "LC10b", "LC10c", "LC10d", "LC11", "LC18"), _side("L"))
_ppk_foreleg = np.flatnonzero((col("receptorType").isin(["putative_ppk23", "putative_ppk25"]) & (col("entryNerve") == "ProLN")).to_numpy())
SENSES["flicker"] = ("Vision: light flicker", by_type("L1", "L2", "L3"), 30.0)
SENSES["object"] = ("Vision: moving object (left)", *_multi((_patch_of(_t45, "L", 600), 100.0), (_lc_small, 60.0)))
SENSES["female"] = ("Female nearby (sight + touch)", *_multi((_lc_female, 100.0), (_ppk_foreleg, 150.0)))
# background streams that define a behavioural state: key -> list of (label, indices, rate Hz)
rng = np.random.default_rng(0)
optic = by_type("T4a", "T5a")
# 5-step brain-state slider (states5.py): mean rate 0 / 0.06 / 0.29 / 0.83 / 1.41 Hz, visual system active
# 0 / 0.5 / 6.5 / 20 / 36 %; sleep lowers activity and reactivity (Tainton-Heap et al. 2021), walking raises it
# brain-wide (Aimon et al. 2023), flight is the most aroused state with the busiest visual system.
_legs = by(**{"class": "mechanosensory_proprioceptive", "subclass": ["chordotonal organ", "leg", "campaniform sensilla", "hair plate"]})
_lam = by_type("L1", "L2", "L3")
_t4o = by_type("T4b", "T4c", "T4d", "T5b", "T5c", "T5d")
STATES = {
    "reaction": [],
    "sleep": [],
    "rest": [("leg load sensors", _legs, 6.0)],
    "walk": [("leg joint and load sensors", _legs, 20.0), ("slow optic flow: lamina L1-L3", _lam, 4.0),
             ("slow optic flow: front-to-back motion detectors T4a/T5a", optic, 6.0)],
    "flight": [("optic flow: lamina L1-L3", _lam, 10.0), ("optic flow: front-to-back motion detectors T4a/T5a", optic, 12.0),
               ("other motion directions T4/T5 b-d", _t4o, 3.0), ("wind on the antennae (JO-C/E)", by_prefix("JO-C", "JO-E"), 15.0),
               ("haltere sensors", by(**{"class": "mechanosensory_proprioceptive", "subclass": "haltere"}), 30.0),
               ("wing sensors", by(**{"class": "mechanosensory_proprioceptive", "subclass": "wing"}), 20.0)],
}
SPONT = {"reaction": 0.0, "sleep": 0.05, "rest": 0.6, "walk": 1.0, "flight": 1.4}   # Hz per neuron (fix3.py: mean 0.8/1.6/2.6 Hz, stable)
# state-dependent reactions (state_react.py): stimulus gain per sense ("*" = all senses) and threshold shifts (mV):
# sleep -> everything harder to excite; walking/flight -> visual gain up; flight -> no jumping, swallowing or singing
STATE_GAIN = {"sleep": {"*": 0.6}, "flight": {"sugar": 0.3, "bitter": 0.3, "female": 0.5}}
STATE_THR = {"sleep": {"all": 1.5}, "walk": {"visual": -0.4}, "flight": {"visual": -1.0, "gate": 1e6}}   # gate: absolute (strong input beat +30 mV)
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


# ---------------------------------------------------------------- connectome
def mirror_partner() -> np.ndarray:
    """Index of the bilateral counterpart of every neuron: same type, opposite soma side, matched by rank."""
    partner = np.arange(N)
    side = col("somaSide").to_numpy(); ty = col("type").to_numpy()
    df = pd.DataFrame({"i": np.arange(N), "ty": ty, "side": side})
    df = df[(df.ty != "") & df.side.isin(["L", "R"])]
    for _, g in df.groupby("ty"):
        L, Rr = g[g.side == "L"].i.to_numpy(), g[g.side == "R"].i.to_numpy()
        if len(L) and len(Rr):
            partner[L] = Rr[np.arange(len(L)) % len(Rr)]
            partner[Rr] = L[np.arange(len(Rr)) % len(L)]
    return partner


def repair_by_symmetry(W):
    """Neurons whose reconstruction is clearly incomplete get the mirrored inputs of their well-traced twin.

    The right MN9 (statusLabel 'RT Hard to trace') has 25 inputs against 92 on the left MN9; flies are
    nearly bilaterally symmetric, so the left neuron's inputs are copied from the right-side partners of its inputs.
    """
    side = col("somaSide").to_numpy()
    mn9 = READ["mn9"]
    good, poor = mn9[side[mn9] == "L"][0], mn9[side[mn9] == "R"][0]
    partner = mirror_partner()
    C = W.tocoo()
    src = W.tocsc()[:, good]
    keep = C.col != poor                                         # drop the incomplete inputs of the poor twin
    rows = np.concatenate([C.row[keep], partner[src.indices]])
    cols = np.concatenate([C.col[keep], np.full(src.nnz, poor)])
    data = np.concatenate([C.data[keep], src.data])
    W2 = sp.csr_matrix((data, (rows, cols)), shape=W.shape, dtype=np.float32)
    W2.sum_duplicates()
    print(f"symmetry repair: right MN9 {t.bodyId[poor]} gets {src.nnz} mirrored inputs of left MN9 {t.bodyId[good]}", flush=True)
    return W2


# ----------------------------------------------------------------
def load_network() -> D.Network:
    t0 = time.time()
    cache = DATA / "cache" / f"counts_traced_min{MIN_SYN}.npz"
    if cache.exists():
        W = sp.load_npz(cache).tocsr()
    else:
        # 150 M rows: read record batches from the memory-mapped Arrow file instead of one big DataFrame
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
    print(f"weights loaded ({time.time() - t0:.0f}s)", flush=True)
    W = repair_by_symmetry(W)
    sign = np.where(t.nt.isin(INHIBITORY), -1.0, 1.0).astype(np.float32)
    sign[(t.nt == "unclear").to_numpy()] = UNCLEAR_SIGN
    if LN_INHIBITORY:  # antennal-lobe local neurons: excitatory LNs act mainly via gap junctions, invisible here
        sign[(col("class") == "ALLN").to_numpy()] = -1.0
    W = sp.diags(sign) @ W
    W = W.tocsr()
    neurons = pd.DataFrame({"root_id": t.bodyId.to_numpy(np.int64), "type": col("type")})
    print(f"network: {N:,} neurons, {W.nnz:,} connections >= {MIN_SYN} synapses ({time.time() - t0:.0f}s)", flush=True)
    return D.Network(neurons, W, MIN_SYN)


ADAPT = None


def rates(net, stims, ms=500.0, trials=1):
    import sim_adapt as A
    dA = np.where(ADAPT, ADAPT_DA, ADAPT_DA_ALL).astype(np.float32)
    _, ids = A.run(net, [(np.asarray(i), r) for i, r in stims], t_run=ms, adapt_mask=np.ones(N, bool), dA=dA, tau_a=ADAPT_TAU, w_syn=W_SYN)
    return np.bincount(ids.astype(np.int64), minlength=net.n) / (ms / 1000)


def check(net):
    def rd(r):
        return "  ".join(f"{k}={np.round(r[v]).astype(int).tolist() if len(v) <= 2 else int((r[v] > 5).sum())}" for k, v in READ.items())
    for key, (label, idx, rate) in SENSES.items():
        r = rates(net, [(idx, rate)])
        print(f"{key:9s} n={len(idx):4d} active={(r > 2).sum():6d}  {rd(r)}", flush=True)
    for st, streams in STATES.items():
        bg = [(i, rr) for _, i, rr in streams]
        r0 = rates(net, bg) if bg else np.zeros(net.n)
        r1 = rates(net, bg + [(SENSES["looming"][1], 100.0)])
        print(f"state {st:8s}: background active={(r0 > 2).sum():6d} | +looming active={(r1 > 2).sum():6d}  {rd(r1)}", flush=True)


def simplify_skeleton(v: np.ndarray, e: np.ndarray, step_nm: float = 3000.0):
    """Keep branch points, tips and one vertex every ~step_nm along each cable; reconnect kept vertices."""
    n = len(v)
    adj = [[] for _ in range(n)]
    for a, b in e.tolist():
        adj[a].append(b); adj[b].append(a)
    deg = [len(x) for x in adj]
    keep = np.zeros(n, bool)
    seen = np.zeros(n, bool)
    new_e = []
    for root in range(n):
        if seen[root]:
            continue
        seen[root] = True; keep[root] = True
        stack = [(root, root, 0.0)]            # (vertex, last kept ancestor, cable length since it)
        while stack:
            u, anc, dist = stack.pop()
            for w in adj[u]:
                if seen[w]:
                    continue
                seen[w] = True
                d = dist + float(np.linalg.norm(v[w] - v[u]))
                if deg[w] != 2 or d >= step_nm:
                    keep[w] = True; new_e.append((anc, w)); stack.append((w, w, 0.0))
                else:
                    stack.append((w, anc, d))
    remap = -np.ones(n, np.int64); remap[keep] = np.arange(keep.sum())
    ne = np.array([(remap[a], remap[b]) for a, b in new_e], np.int64).reshape(-1, 2)
    return v[keep], ne


# ---------------------------------------------------------------- output
def write_b64(name: str, arr: np.ndarray) -> int:
    data = base64.b64encode(gzip.compress(np.ascontiguousarray(arr).tobytes(), 6))
    (OUT / name).write_bytes(data)
    return len(data)


def main():
    global ADAPT
    net = load_network()
    ADAPT = np.zeros(N, bool); ADAPT[adapt_idx()] = True
    if "--check" in sys.argv:
        check(net)
        return
    OUT.mkdir(exist_ok=True)

    # positions: soma (8 nm voxels), else "to soma" point, else skeleton centroid (1 nm)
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
    print(f"positions: {np.isnan(pos[:, 0]).sum()} neurons still without position", flush=True)

    # anatomical frame: x = anterior->posterior (brain at -x), y = right->left, z = ventral->dorsal (back up),
    # so the fly lies belly-down on the x-y "table"
    ok = ~np.isnan(pos[:, 0])
    lo, hi = np.nanpercentile(pos[ok], 0.5, 0), np.nanpercentile(pos[ok], 99.5, 0)
    center = (lo + hi) / 2
    ap = int(np.argmax(hi - lo))                                   # the CNS is longest front-to-back
    side = col("somaSide").to_numpy()
    dL, dR = np.nanmean(pos[side == "L"], 0), np.nanmean(pos[side == "R"], 0)
    rest = [a for a in range(3) if a != ap]
    lr = max(rest, key=lambda a: abs(dL[a] - dR[a]))                # left and right somata separate along it
    dv = next(a for a in rest if a != lr)
    s_ap = -np.sign(np.nanmean(pos[READ["gf"], ap]) - center[ap]) or 1.0       # brain anterior -> negative x
    # left side -> NEGATIVE y: with x posterior and z dorsal this keeps the frame a proper rotation
    # (left -> +y made a mirror image, found by anatomy_check.py: det = -1)
    s_lr = -np.sign(dL[lr] - dR[lr]) or -1.0
    kc, gng = by(**{"class": "Kenyon_Cell"}), by_prefix("GNG")
    s_dv = np.sign(np.nanmean(pos[kc, dv]) - np.nanmean(pos[gng, dv])) or 1.0   # Kenyon cells dorsal, GNG ventral
    print(f"axes: AP={ap} LR={lr} DV={dv} signs {s_ap:+.0f} {s_lr:+.0f} {s_dv:+.0f}", flush=True)

    def tf(v):
        v = (np.asarray(v, float) - center) / 1000.0
        return np.stack([v[:, ap] * s_ap, v[:, lr] * s_lr, v[:, dv] * s_dv], 1).astype(np.float32)

    P = tf(np.nan_to_num(pos, nan=0.0))
    P[~ok] = 0
    # nerve cord: neurons that live in the body part; the neck lies between brain and nerve-cord somata
    sc = col("superclass").to_numpy()
    vnc = np.flatnonzero(np.isin(sc, ["vnc_intrinsic", "vnc_sensory", "vnc_motor", "vnc_efferent",
                                      "ascending_neuron", "sensory_ascending"]))
    brain_x = np.percentile(P[np.isin(sc, ["cb_intrinsic", "ol_intrinsic"]), 0], 99)
    vnc_x = np.percentile(P[vnc, 0], 2)
    neck_x = float((brain_x + vnc_x) / 2)
    print(f"neck at x={neck_x:.0f} um (brain edge {brain_x:.0f}, nerve cord edge {vnc_x:.0f})", flush=True)
    M = np.zeros((3, 3)); M[0, ap] = s_ap; M[1, lr] = s_lr; M[2, dv] = s_dv
    assert np.linalg.det(M) > 0, "axis frame would mirror the fly"

    sizes = {}
    W = net.W
    sizes["net_indptr.b64.txt"] = write_b64("net_indptr.b64.txt", W.indptr.astype(np.int32))
    ind = W.indices.astype(np.int32)
    half = len(ind) // 2   # keep every file under the 16 MB publish limit
    sizes["net_indices1.b64.txt"] = write_b64("net_indices1.b64.txt", ind[:half])
    sizes["net_indices2.b64.txt"] = write_b64("net_indices2.b64.txt", ind[half:])
    sizes["net_w.b64.txt"] = write_b64("net_w.b64.txt", np.round(W.data).astype(np.int16))
    sizes["neurons_pos.b64.txt"] = write_b64("neurons_pos.b64.txt", P)
    # tissue shape: a random sample of synapses (synapse_cloud.py) fills the neuropil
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

    # key neurons drawn as skeletons
    keys = set()
    for v in READ.values():
        keys |= set(int(i) for i in v[:40])
    for key, (_, idx, rate) in SENSES.items():
        r = rates(net, [(idx, rate)], ms=EARLY_MS)
        r[idx] = 0
        down = [int(i) for i in np.argsort(-r)[:KEY_DOWN] if r[i] > 0]
        st = idx if len(idx) <= KEY_STIM else rng.choice(idx, KEY_STIM, replace=False)
        keys |= set(int(i) for i in st) | set(down)
        print(f"  keys {key}: {len(st)} sensory + {len(down)} downstream", flush=True)
    for st, streams in STATES.items():
        for _, idx, _ in streams:
            keys |= set(int(i) for i in (idx if len(idx) <= 15 else rng.choice(idx, 15, replace=False)))
    keys = sorted(keys)
    print(f"{len(keys)} key neurons; fetching surface meshes...", flush=True)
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

    # electrical synapses of the escape circuit (gaps.py, gap_test.py: TTMn and PSI follow the GF 1:1 within 0.1 ms)
    import gaps as G
    GAPS = [dict(pre=p, post=q, pulse=10.0, pos=[float(x) for x in tf(c[None])[0]], gap_um=round(d / 1000, 2), label=lab)
            for p, q, c, d, lab in G.find(sys.modules[__name__])]
    print(f"electrical synapses: {len(GAPS)}", flush=True)

    # optional stricter transmitter rules, applied in the page as a per-neuron output factor
    alln = (col("class") == "ALLN").to_numpy()
    strict_neg = np.flatnonzero(alln & ~t.nt.isin(INHIBITORY).to_numpy())
    strict_zero = np.flatnonzero((t.nt == "unclear").to_numpy() & ~alln)

    meta = dict(
        N=N, nnz=int(W.nnz), types=types, classes=classes, supers=supers, nts=nts,
        groups=[dict(key=k, label=l) for k, l in GROUPS],
        senses={k: dict(label=l, rate=float(np.max(r)), idx=[int(i) for i in idx],
                        **({"rates": [float(x) for x in r]} if np.ndim(r) else {})) for k, (l, idx, r) in SENSES.items()},
        dAall=ADAPT_DA_ALL,
        gaps=GAPS,
        noAdapt=[int(i) for i in np.flatnonzero(np.isin(col("superclass").to_numpy(), ["cb_motor", "vnc_motor", "vnc_efferent"]))],  # motor neurons sustain firing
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
    for k, v in sizes.items():
        print(f"  {k:24s} {v / 1e6:6.2f} MB")
    print(f"total {sum(sizes.values()) / 1e6:.1f} MB, {len(kept)} meshes", flush=True)


if __name__ == "__main__":
    main()
