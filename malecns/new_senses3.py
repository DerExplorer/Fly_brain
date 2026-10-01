import sys, numpy as np
sys.argv.append("--noop")
import new_senses as NS
B, A, R, kw, col = NS.B, NS.A, NS.R, NS.kw, NS.col
net = NS.net; P1 = NS.P1; grp = NS.grp
ppk = np.flatnonzero((col("receptorType").isin(["putative_ppk23", "putative_ppk25"]) & (col("entryNerve") == "ProLN")).to_numpy())
lc = np.intersect1d(B.by_type("LC10a", "LC10b", "LC10c", "LC10d", "LC11", "LC18"), np.flatnonzero((col("somaSide") == "L").to_numpy()))
for name, st in {"sight only (LC 60)": [(lc, 60.0)], "sight + foreleg touch": [(lc, 60.0), (ppk, 150.0)], "sight 100 + touch": [(lc, 100.0), (ppk, 150.0)]}.items():
    t, i = A.run(net, st, t_run=500, stim_ms=500, **kw)
    r = np.bincount(i.astype(np.int64), minlength=B.N) / 0.5
    print(f"{name}: P1 {int((r[P1] > 2).sum())}/{len(P1)} pIP10={r[R['pip10']].round().tolist()} dPR1={r[R['dpr1']].round().tolist()} wingMN={int((r[R['wingmn']] > 5).sum())}", flush=True)
