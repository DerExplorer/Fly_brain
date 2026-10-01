"""Candidate stimuli: real vision and female pheromones. How far do they spread; does the pheromone reach courtship?"""
import sys

import numpy as np

sys.argv.append("--noop")
import build_male as B
import sim_adapt as A

net = B.load_network()
core = np.zeros(B.N, bool); core[B.adapt_idx()] = True
dA = np.where(core, B.ADAPT_DA, 1.0).astype(np.float32)
kw = dict(adapt_mask=np.ones(B.N, bool), dA=dA, tau_a=B.ADAPT_TAU, w_syn=B.W_SYN)
R = B.READ
grp = np.array([B.group_of(s, c) for s, c in zip(B.col("superclass"), B.col("class"))])
col = B.col


def patch(types, side, n, seed=0):
    """n neurons of the given types on one side, nearest to one of them: a small spot in the visual field."""
    idx = np.intersect1d(B.by_type(*types), np.flatnonzero((col("somaSide") == side).to_numpy()))
    pos = np.stack([np.asarray(p, float) if p is not None else np.full(3, np.nan) for p in B.t.somaLocation.to_numpy()[idx]])
    ok = ~np.isnan(pos[:, 0]); idx, pos = idx[ok], pos[ok]
    c = pos[np.random.default_rng(seed).integers(len(idx))]
    return idx[np.argsort(((pos - c) ** 2).sum(1))[:n]]


P1 = np.intersect1d(B.by_prefix("pC1"), B.by(dimorphism="male-specific"))
cands = {
    "flicker (L1-L3, both eyes)": (B.by_type("L1", "L2", "L3"), 30.0),
    "moving object (left eye, T4/T5 patch)": (patch(["T4a", "T4b", "T4c", "T4d", "T5a", "T5b", "T5c", "T5d"], "L", 250), 80.0),
    "female touch (foreleg ppk23+ppk25)": (np.flatnonzero((col("receptorType").isin(["putative_ppk23", "putative_ppk25"]) & (col("entryNerve") == "ProLN")).to_numpy()), 80.0),
}
for name, (idx, rate) in cands.items():
    t, i = A.run(net, [(idx, rate)], t_run=400, stim_ms=300, **kw)
    f = np.setdiff1d(np.unique(i), idx)
    g = np.bincount(grp[f], minlength=len(B.GROUPS))
    r = np.bincount(i.astype(np.int64), minlength=B.N) / 0.4
    print(f"{name}: stim {len(idx)}, responding {len(f)}  " + " ".join(f"{k}={c}" for (k, _), c in zip(B.GROUPS, g) if c), flush=True)
    print(f"   P1 active {int((r[P1] > 2).sum())}/{len(P1)}  pIP10={r[R['pip10']].round().tolist()} dPR1={r[R['dpr1']].round().tolist()} "
          f"GF={r[R['gf']].round().tolist()} wingMN={int((r[R['wingmn']] > 5).sum())} legMN={int((r[R['legmn']] > 5).sum())}", flush=True)
