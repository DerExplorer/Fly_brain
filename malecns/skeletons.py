"""Fetch and parse MaleCNS neuroglancer-precomputed skeletons (public GCS bucket, 1 nm units)."""
from __future__ import annotations

import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np

BASE = "https://storage.googleapis.com/flyem-male-cns/v1.0/segmentation/skeletons-malecns/skeletons-precomputed/"
CACHE = Path(__file__).resolve().parent / "skel"


def parse(buf: bytes) -> tuple[np.ndarray, np.ndarray]:
    nv, ne = np.frombuffer(buf, dtype="<u4", count=2)
    v = np.frombuffer(buf, dtype="<f4", count=int(nv) * 3, offset=8).reshape(-1, 3)
    e = np.frombuffer(buf, dtype="<u4", count=int(ne) * 2, offset=8 + int(nv) * 12).reshape(-1, 2)
    return v, e


def fetch_one(body: int) -> bytes | None:
    f = CACHE / f"{body}.bin"
    if f.exists():
        return f.read_bytes()
    for attempt in range(3):
        try:
            with urllib.request.urlopen(BASE + str(body), timeout=60) as r:
                data = r.read()
            f.write_bytes(data)
            return data
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except Exception:
            time.sleep(1 + attempt)
    return None


def fetch_many(bodies, threads: int = 32, label: str = "skeletons") -> dict[int, tuple[np.ndarray, np.ndarray]]:
    CACHE.mkdir(exist_ok=True)
    out, t0 = {}, time.time()
    bodies = list(dict.fromkeys(int(b) for b in bodies))
    with ThreadPoolExecutor(threads) as ex:
        futs = {ex.submit(fetch_one, b): b for b in bodies}
        for k, fu in enumerate(as_completed(futs), 1):
            data = fu.result()
            if data and len(data) >= 8:
                v, e = parse(data)
                if len(v):
                    out[futs[fu]] = (v, e)
            if k % 2000 == 0 or k == len(bodies):
                print(f"  {label} {k}/{len(bodies)}  ({time.time() - t0:.0f}s, {len(out)} ok)", flush=True)
    return out


if __name__ == "__main__":
    # prefetch skeletons of traced neurons that have no soma position
    import pandas as pd
    a = pd.read_feather(Path(__file__).parent / "data" / "body-annotations-male-cns-v1.0-minconf-0.5.feather")
    t = a[a.status == "Traced"]
    missing = t[t.somaLocation.isna() & t.tosomaLocation.isna()].bodyId.astype(int).tolist()
    print(len(missing), "neurons without soma position", flush=True)
    fetch_many(missing)
