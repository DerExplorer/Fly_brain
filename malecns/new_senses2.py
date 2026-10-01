import sys, numpy as np
sys.argv.append("--noop")
import new_senses as NS
B, A, R, kw, col = NS.B, NS.A, NS.R, NS.kw, NS.col
net = NS.net; P1 = NS.P1; grp = NS.grp
ppk = lambda nerves: np.flatnonzero((col("receptorType").isin(["putative_ppk23", "putative_ppk25"]) & col("entryNerve").isin(nerves)).to_numpy())
TT = ["T4a", "T4b", "T4c", "T4d", "T5a", "T5b", "T5c", "T5d"]
cands = {
    "female touch foreleg 150Hz": (ppk(["ProLN"]), 150.0),
    "female touch all legs 150Hz": (ppk(["ProLN", "MesoLN", "MetaLN"]), 150.0),
    "moving object: T4/T5 patch 600": (NS.patch(TT, "L", 600), 100.0),
    "moving object: LC10/LC11/LC18 left (small-object detectors)": (np.intersect1d(B.by_type("LC10a", "LC10b", "LC10c", "LC10d", "LC11", "LC18"), np.flatnonzero((col("somaSide") == "L").to_numpy())), 60.0),
}
for name, (idx, rate) in cands.items():
    t, i = A.run(net, [(idx, rate)], t_run=400, stim_ms=300, **kw)
    f = np.setdiff1d(np.unique(i), idx); g = np.bincount(grp[f], minlength=len(B.GROUPS))
    r = np.bincount(i.astype(np.int64), minlength=B.N) / 0.4
    print(f"{name}: stim {len(idx)}, responding {len(f)}  " + " ".join(f"{k}={c}" for (k, _), c in zip(B.GROUPS, g) if c), flush=True)
    print(f"   P1 {int((r[P1] > 2).sum())}/{len(P1)} pIP10={r[R['pip10']].round().tolist()} GF={r[R['gf']].round().tolist()} wingMN={int((r[R['wingmn']] > 5).sum())} legMN={int((r[R['legmn']] > 5).sum())}", flush=True)
