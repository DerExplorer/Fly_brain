"""Fetch MaleCNS neuron surface meshes (neuroglancer legacy .ngmesh, nm) and simplify them for the browser."""
from __future__ import annotations

import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np

BASE = "https://storage.googleapis.com/flyem-male-cns/v1.0/segmentation/single-res-meshes/"
CACHE = Path(__file__).resolve().parent / "mesh_cache"
FACES_TARGET = 1200
_lock = threading.Lock()   # fast_simplification is not thread-safe


def parse(buf: bytes) -> tuple[np.ndarray, np.ndarray]:
    nv = int(np.frombuffer(buf, "<u4", 1)[0])
    v = np.frombuffer(buf, "<f4", nv * 3, 4).reshape(-1, 3)
    f = np.frombuffer(buf, "<u4", offset=4 + nv * 12).reshape(-1, 3)
    return v, f


def simplify(v, f):
    import fast_simplification
    if len(f) > FACES_TARGET:
        with _lock:
            # agg=10: the default aggressiveness stalls on connectome meshes (many small components)
            v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int64),
                                                target_reduction=1 - FACES_TARGET / len(f), agg=10)
    return v.astype(np.float32), f.astype(np.int32)


def fetch_one(body: int):
    c = CACHE / f"{body}.npz"
    if c.exists():
        z = np.load(c)
        return z["v"], z["f"]
    for attempt in range(3):
        try:
            with urllib.request.urlopen(BASE + f"{body}.ngmesh", timeout=180) as r:
                data = r.read()
            v, f = simplify(*parse(data))
            np.savez_compressed(c, v=v, f=f)
            return v, f
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except Exception:
            time.sleep(2 + attempt)
    return None


def fetch_many(bodies, threads: int = 16):
    CACHE.mkdir(exist_ok=True)
    out, t0 = {}, time.time()
    bodies = list(dict.fromkeys(int(b) for b in bodies))
    with ThreadPoolExecutor(threads) as ex:
        futs = {ex.submit(fetch_one, b): b for b in bodies}
        for k, fu in enumerate(as_completed(futs), 1):
            r = fu.result()
            if r is not None and len(r[1]):
                out[futs[fu]] = r
            if k % 25 == 0 or k == len(bodies):
                print(f"  meshes {k}/{len(bodies)}  ({time.time() - t0:.0f}s, {len(out)} ok)", flush=True)
    return out
