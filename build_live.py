"""Build data files for the live, in-browser fly brain simulation (live/ folder).

Run from the flyviz folder:
    FLYPOKE_DATA=../flypoke/data PYTHONPATH=../flypoke/src uv run --no-project \
        --with cloud-volume --with fast-simplification --with pandas --with pyarrow --with scipy --with rich \
        python build_live.py
"""
from __future__ import annotations

import gzip
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

import build_viz as B
from flypoke import data as D
from flypoke import sim as S
from senses import SENSES

OUT = Path(__file__).resolve().parent / "live"
KEY_STIM_PER_SENSE = 20      # sensory neurons per sense drawn as 3D shapes
KEY_DOWNSTREAM_PER_SENSE = 105
EARLY_MS = 150.0             # rank downstream neurons by early activity (before any loop builds up)
B.FACES_TARGET = 1200

# display groups: key -> (label, predicate on the annotation row)
GROUPS = [
    ("sensory", "Sensory inputs"),
    ("al", "Antennal lobe (smell)"),
    ("mb", "Mushroom bodies (memory)"),
    ("lh", "Lateral horn (innate responses)"),
    ("cx", "Central complex (navigation)"),
    ("visual", "Visual system"),
    ("descending", "Descending: commands to body"),
    ("motor", "Motor neurons"),
    ("central", "Other central"),
]
GROUP_ID = {k: i for i, (k, _) in enumerate(GROUPS)}


def group_of(row) -> int:
    sc, cc = str(row.super_class), str(row.cell_class)
    if sc in ("sensory", "sensory_ascending"):
        return GROUP_ID["sensory"]
    if cc.startswith("AL") or cc == "olfactory":
        return GROUP_ID["al"]
    if cc in ("Kenyon_Cell", "MBON", "DAN", "MBIN") or cc.startswith("MB"):
        return GROUP_ID["mb"]
    if cc.startswith("LH"):
        return GROUP_ID["lh"]
    if cc == "CX":
        return GROUP_ID["cx"]
    if sc in ("optic", "visual_projection", "visual_centrifugal"):
        return GROUP_ID["visual"]
    if sc == "descending":
        return GROUP_ID["descending"]
    if sc == "motor":
        return GROUP_ID["motor"]
    return GROUP_ID["central"]


def write_gz(name: str, arr: np.ndarray) -> int:
    data = gzip.compress(np.ascontiguousarray(arr).tobytes(), 6)
    (OUT / name).write_bytes(data)
    return len(data)


def pick_keys(net: D.Network) -> tuple[list[int], dict]:
    rng = np.random.default_rng(0)
    keys: list[int] = []
    per_sense = {}
    fixed = net.index_of(B.MN9).tolist() + net.select("cell_type=DNp01").tolist()
    for key, (_, sel, rate) in SENSES.items():
        stim = net.select(sel)
        rec = S.run(net, [S.Stimulus(stim, rate)], S.Params(t_run=EARLY_MS), n_trials=2, seed=0)
        counts = np.bincount(rec.ids, minlength=net.n).astype(float)
        counts[stim] = 0
        down = [int(i) for i in np.argsort(-counts)[:KEY_DOWNSTREAM_PER_SENSE] if counts[i] > 0]
        st = stim if len(stim) <= KEY_STIM_PER_SENSE else rng.choice(stim, KEY_STIM_PER_SENSE, replace=False)
        per_sense[key] = len(down)
        keys += [int(i) for i in st] + down
        print(f"  {key}: {len(st)} sensory + {len(down)} downstream", flush=True)
    keys = sorted(set(keys) | set(fixed))
    return keys, per_sense


def main():
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    net = D.build_network()
    n = net.neurons
    ann = pd.read_csv(D.ensure_data()[0], sep="\t", usecols=["root_id", "pos_x", "pos_y", "pos_z"],
                      dtype={"root_id": np.int64}).set_index("root_id")
    pos = ann.loc[n["root_id"].to_numpy(), ["pos_x", "pos_y", "pos_z"]].to_numpy(dtype=np.float64) * B.VOXEL_NM
    center = (np.nanmin(pos, 0) + np.nanmax(pos, 0)) / 2

    def tf(v):  # nm -> centred µm, dorsal up
        w = (np.asarray(v, dtype=np.float64) - center) / 1000.0
        w[:, 1] *= -1
        return w.astype(np.float32)

    sizes = {}
    # connectome (CSR, rows = presynaptic)
    W = net.W.tocsr()
    sizes["net_indptr.bin"] = write_gz("net_indptr.bin", W.indptr.astype(np.int32))
    sizes["net_indices.bin"] = write_gz("net_indices.bin", W.indices.astype(np.int32))
    sizes["net_w.bin"] = write_gz("net_w.bin", np.round(W.data).astype(np.int16))

    # neurons: positions + compact annotations
    sizes["neurons_pos.bin"] = write_gz("neurons_pos.bin", np.nan_to_num(tf(pos)))
    types = sorted(n["cell_type"].dropna().astype(str).unique().tolist())
    tix = {t: i + 1 for i, t in enumerate(types)}
    type_id = n["cell_type"].map(lambda t: tix.get(str(t), 0) if pd.notna(t) else 0).to_numpy(np.uint16)
    classes = sorted(n["cell_class"].dropna().astype(str).unique().tolist())
    cix = {t: i + 1 for i, t in enumerate(classes)}
    class_id = n["cell_class"].map(lambda t: cix.get(str(t), 0) if pd.notna(t) else 0).to_numpy(np.uint16)
    supers = sorted(n["super_class"].dropna().astype(str).unique().tolist())
    six = {t: i + 1 for i, t in enumerate(supers)}
    super_id = n["super_class"].map(lambda t: six.get(str(t), 0) if pd.notna(t) else 0).to_numpy(np.uint8)
    nts = ["", "acetylcholine", "gaba", "glutamate", "dopamine", "serotonin", "octopamine"]
    nt_id = n["top_nt"].map(lambda t: nts.index(t) if t in nts else 0).to_numpy(np.uint8)
    side_id = n["side"].map({"left": 1, "right": 2, "center": 3}).fillna(0).to_numpy(np.uint8)
    group_id = np.array([group_of(r) for r in n.itertuples()], dtype=np.uint8)
    sizes["neurons_type.bin"] = write_gz("neurons_type.bin", type_id)
    sizes["neurons_class.bin"] = write_gz("neurons_class.bin", class_id)
    sizes["neurons_small.bin"] = write_gz("neurons_small.bin", np.stack([super_id, nt_id, side_id, group_id], 1))
    sizes["neurons_root.bin"] = write_gz("neurons_root.bin", n["root_id"].to_numpy(np.int64))

    print("choosing key neurons...", flush=True)
    keys, per_sense = pick_keys(net)
    print(f"{len(keys)} key neurons; fetching meshes...", flush=True)
    rids = n["root_id"].to_numpy()[keys].tolist()
    meshes = B.fetch_meshes(rids)

    # meshes: per key neuron, local uint16 faces; vertices quantised to int16 at 0.05 µm
    kept, vcount, fcount, verts, faces = [], [], [], [], []
    for k, rid in zip(keys, rids):
        if rid not in meshes:
            continue
        v, f = meshes[rid]
        if len(v) > 65535:
            continue
        kept.append(k)
        vcount.append(len(v)); fcount.append(len(f))
        verts.append(np.round(tf(v) * 20).astype(np.int16))
        faces.append(f.astype(np.uint16))
    sizes["mesh_verts.bin"] = write_gz("mesh_verts.bin", np.concatenate(verts))
    sizes["mesh_faces.bin"] = write_gz("mesh_faces.bin", np.concatenate(faces))

    meta = dict(
        N=int(net.n), nnz=int(W.nnz),
        types=[""] + types, classes=[""] + classes, supers=[""] + supers, nts=nts,
        groups=[dict(key=k, label=l) for k, l in GROUPS],
        senses={k: dict(label=l, rate=r, idx=net.select(sel).tolist()) for k, (l, sel, r) in SENSES.items()},
        al=net.select("cell_class=ALPN|ALLN").tolist(),
        mn9=net.index_of(B.MN9).tolist(),
        gf=net.select("cell_type=DNp01").tolist(),
        mesh=dict(keys=kept, vcount=vcount, fcount=fcount, scale=1 / 20),
        files={k: v for k, v in sizes.items()},
    )
    # artifact hosting serves text, not raw binary: ship each gzip file as base64 text
    import base64
    meta["files"] = {}
    for name in sizes:
        t = name.replace(".bin", ".b64.txt")
        (OUT / t).write_text(base64.b64encode((OUT / name).read_bytes()).decode("ascii"), encoding="ascii")
        meta["files"][t] = (OUT / t).stat().st_size
    (OUT / "meta.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    total = sum(sizes.values()) + (OUT / "meta.json").stat().st_size
    for k, v in sizes.items():
        print(f"  {k:18s} {v / 1e6:6.2f} MB")
    print(f"total {total / 1e6:.1f} MB, {len(kept)} meshes, {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
