import os, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import build_viz as B
ann = B.FLYPOKE / "data" / "Supplemental_file1_neuron_annotations.tsv"
df = pd.read_csv(ann, sep="\t", usecols=["root_id", "cell_sub_class"], low_memory=False)
ids = df[df.cell_sub_class.isin(["sugar", "bitter", "ingestion_motor_neuron"])].root_id.astype("int64").tolist()
print(len(ids), "neurons to prefetch", flush=True)
B.fetch_meshes(ids)
