"""Build a 3D HTML visualisation of flypoke simulations on FlyWire neuron meshes.

Run from the flyviz folder:
    uv run --project ../flypoke --with cloud-volume --with fast-simplification python build_viz.py
"""
from __future__ import annotations

import base64
import json
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FLYPOKE = HERE.parent / "flypoke"
os.environ.setdefault("FLYPOKE_DATA", str(FLYPOKE / "data"))

from flypoke import data as D  # noqa: E402
from flypoke import sim as S  # noqa: E402

MESH_CACHE = HERE / "mesh_cache"
OUT_HTML = HERE / "fly_brain_3d.html"
TEMPLATE = HERE / "template.html"

TRIALS = 5
BIN_MS = 20.0
TOP_DOWNSTREAM = 120          # most active non-stimulated neurons per condition (union taken)
FACES_TARGET = 2500           # faces per neuron after simplification
VOXEL_NM = np.array([4.0, 4.0, 40.0])  # annotation positions are in FlyWire voxels
MN9 = [720575940660219265, 720575940618238523]


def simulate(net: D.Network):
    sugar = net.select("cell_sub_class=sugar")
    bitter = net.select("cell_sub_class=bitter")
    conds = {
        "sugar": [S.Stimulus(sugar, 150.0)],
        "bitter": [S.Stimulus(bitter, 150.0)],
        "sugar_bitter": [S.Stimulus(sugar, 150.0), S.Stimulus(bitter, 150.0)],
    }
    params = S.Params()
    n_bins = int(params.t_run / BIN_MS)
    out = {}
    for name, stim in conds.items():
        t0 = time.time()
        rec = S.run(net, stim, params, n_trials=TRIALS, seed=0)
        rates = rec.rates(net.n)
        # time-binned rate (Hz) averaged over trials, kept sparse: only neurons that spike
        b = np.minimum((rec.times / BIN_MS).astype(np.int64), n_bins - 1)
        spiking = np.unique(rec.ids)
        pos = {int(i): k for k, i in enumerate(spiking)}
        binned = np.zeros((len(spiking), n_bins), dtype=np.float32)
        np.add.at(binned, (np.searchsorted(spiking, rec.ids), b), 1.0)
        binned /= TRIALS * BIN_MS / 1000.0
        out[name] = dict(rates=rates, spiking=spiking, pos=pos, binned=binned,
                         stim=np.concatenate([s.indices for s in stim]))
        print(f"  {name}: {len(spiking)} neurons spiked, {time.time() - t0:.0f}s", flush=True)
    return out, n_bins


def pick_neurons(net: D.Network, sims) -> np.ndarray:
    keep = set(net.index_of(MN9).tolist())
    keep |= set(net.select("cell_sub_class=sugar").tolist())
    keep |= set(net.select("cell_sub_class=bitter").tolist())
    keep |= set(net.select("cell_sub_class=ingestion_motor_neuron").tolist())
    for s in sims.values():
        r = s["rates"].copy()
        r[s["stim"]] = 0
        top = np.argsort(-r)[:TOP_DOWNSTREAM]
        keep |= set(int(i) for i in top if r[i] > 1.0)
    return np.array(sorted(keep))


def fetch_meshes(root_ids: list[int]) -> dict[int, tuple[np.ndarray, np.ndarray]]:
    from cloudvolume import CloudVolume
    import fast_simplification

    MESH_CACHE.mkdir(exist_ok=True)
    vol = CloudVolume("precomputed://gs://flywire_v141_m783", use_https=True, progress=False)

    lock = threading.Lock()

    def simplify(v, fc):
        # agg=10: the default aggressiveness stalls on FlyWire meshes (many small components)
        if len(fc) > FACES_TARGET:
            with lock:  # fast_simplification is not thread-safe
                v, fc = fast_simplification.simplify(v, fc.astype(np.int64),
                                                     target_reduction=1 - FACES_TARGET / len(fc), agg=10)
        return v.astype(np.float32), fc.astype(np.int32)

    def one(rid: int):
        f = MESH_CACHE / f"{rid}.npz"
        if f.exists():
            z = np.load(f)
            v, fc = z["v"], z["f"]
        else:
            m = list(vol.mesh.get(rid).values())[0]
            v, fc = m.vertices.astype(np.float32), m.faces.astype(np.int64)
        v, fc = simplify(v, fc)
        np.savez_compressed(f, v=v, f=fc)
        return rid, v, fc

    res = {}
    t0 = time.time()
    with ThreadPoolExecutor(16) as ex:
        futs = [ex.submit(one, r) for r in root_ids]
        for k, fu in enumerate(as_completed(futs), 1):
            try:
                rid, v, fc = fu.result()
                res[rid] = (v, fc)
            except Exception as e:  # keep going; a missing neuron just isn't drawn
                print(f"  mesh failed: {e}", flush=True)
            if k % 10 == 0 or k == len(futs):
                print(f"  meshes {k}/{len(futs)}  ({time.time() - t0:.0f}s)", flush=True)
    return res


def b64(a: np.ndarray) -> str:
    return base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()


def main():
    print("loading network...", flush=True)
    net = D.build_network()
    n = net.neurons
    print("simulating...", flush=True)
    sims, n_bins = simulate(net)
    idx = pick_neurons(net, sims)
    rids = n["root_id"].to_numpy()[idx].tolist()
    print(f"rendering {len(idx)} neurons; fetching meshes...", flush=True)
    meshes = fetch_meshes(rids)

    # brain context: somata / representative points of every neuron
    ann = D.ensure_data()[0]
    import pandas as pd
    pts = pd.read_csv(ann, sep="\t", usecols=["pos_x", "pos_y", "pos_z"]).dropna().to_numpy() * VOXEL_NM
    rng = np.random.default_rng(0)
    pts = pts[rng.choice(len(pts), size=min(40000, len(pts)), replace=False)]

    all_v = np.concatenate([v for v, _ in meshes.values()] + [pts])
    center = (all_v.min(0) + all_v.max(0)) / 2
    scale = 1.0 / 1000.0  # nm -> micrometres

    def tf(v):  # centre, µm, flip y so dorsal is up
        w = (v - center) * scale
        w[:, 1] *= -1
        return w.astype(np.float32)

    neurons = []
    for i, rid in zip(idx, rids):
        if rid not in meshes:
            continue
        v, fc = meshes[rid]
        row = n.iloc[i]
        acts = {}
        for name, s in sims.items():
            k = s["pos"].get(int(i))
            acts[name] = dict(
                rate=round(float(s["rates"][i]), 1),
                stim=bool(np.isin(i, s["stim"])),
                bins=None if k is None else b64(np.round(s["binned"][k]).astype(np.uint16)),
            )
        neurons.append(dict(
            id=str(rid),
            type=str(row.cell_type) if pd.notna(row.cell_type) else "",
            super=str(row.super_class) if pd.notna(row.super_class) else "",
            sub=str(row.cell_sub_class) if pd.notna(row.cell_sub_class) else "",
            side=str(row.side) if pd.notna(row.side) else "",
            nt=str(row.top_nt) if pd.notna(row.top_nt) else "",
            v=b64(tf(v)), f=b64(fc.astype(np.uint32)),
            act=acts,
        ))

    payload = dict(bin_ms=BIN_MS, n_bins=n_bins, trials=TRIALS,
                   points=b64(tf(pts)), neurons=neurons)
    html = TEMPLATE.read_text(encoding="utf-8").replace("/*__DATA__*/null", json.dumps(payload))
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"wrote {OUT_HTML} ({OUT_HTML.stat().st_size / 1e6:.1f} MB), {len(neurons)} neurons", flush=True)


if __name__ == "__main__":
    sys.exit(main())
