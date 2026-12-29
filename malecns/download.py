"""Download the MaleCNS v1.0 tables and synapse sample into malecns/data (~1.1 GB)."""
import shutil
import urllib.request
from pathlib import Path

BASE = "https://storage.googleapis.com/flyem-male-cns/v1.0/"
TABLES = BASE + "connectome-data/flat-connectome/"
DATA = Path(__file__).resolve().parent / "data"

FILES = {
    "body-annotations-male-cns-v1.0-minconf-0.5.feather": TABLES + "body-annotations-male-cns-v1.0-minconf-0.5.feather",
    "body-neurotransmitters-male-cns-v1.0.feather": TABLES + "body-neurotransmitters-male-cns-v1.0.feather",
    "connectome-weights.feather": TABLES + "connectome-weights-male-cns-v1.0-minconf-0.5.feather",
}
for lvl in range(4):
    FILES[f"syn/level{lvl}.shard"] = f"{BASE}male-cns-v1.0-synapses-precomputed/by_spatial_level_{lvl}/0.shard"

for name, url in FILES.items():
    dst = DATA / name
    if dst.exists():
        continue
    dst.parent.mkdir(parents=True, exist_ok=True)
    print(name, flush=True)
    tmp = dst.with_name(dst.name + ".part")
    with urllib.request.urlopen(url) as r, open(tmp, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    tmp.replace(dst)
