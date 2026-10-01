"""Check the model behaviour in every brain state: background stability and the main sensorimotor responses."""
import numpy as np

import build_male as B
import gaps as G
import sim_adapt as A

net = B.load_network()
core = np.zeros(B.N, bool)
core[B.adapt_idx()] = True
motor = np.isin(B.col("superclass").to_numpy(), ["cb_motor", "vnc_motor", "vnc_efferent"])
dA = np.where(core, B.ADAPT_DA, np.where(motor, 0.0, B.ADAPT_DA_ALL)).astype(np.float32)
kw = dict(adapt_mask=np.ones(B.N, bool), dA=dA, tau_a=B.ADAPT_TAU, w_syn=B.W_SYN)
grp = np.array([B.group_of(s, c) for s, c in zip(B.col("superclass"), B.col("class"))])
VIS = grp == B.GID["visual"]
R = B.READ
GATE = np.concatenate([R["mn9"], R["ttmn"], R["pip10"], R["dpr1"]])
pairs = G.find(B)
gaps = (np.array([p[0] for p in pairs]), np.array([p[1] for p in pairs]), np.full(len(pairs), 10.0, np.float32))


def thresholds(state):
    m = B.STATE_THR.get(state, {})
    t = np.full(B.N, m.get("all", 0.0), np.float32)
    t[VIS] += m.get("visual", 0.0)
    if m.get("gate"):
        t[GATE] += m["gate"]
    return t


def gain(state, sense):
    g = B.STATE_GAIN.get(state, {})
    return g.get(sense, g.get("*", 1.0))


def rates(i, ms):
    return np.bincount(i.astype(np.int64), minlength=B.N) / (ms / 1000)


for state in B.STATES:
    bg = [(i, r) for _, i, r in B.STATES[state]]
    run = dict(spont_hz=B.SPONT[state], thr=thresholds(state), gaps=gaps, **kw)
    line = [f"{state:8s}"]
    if bg or B.SPONT[state]:
        t, _ = A.run(net, bg, t_run=2000, **run)
        line.append("background " + " ".join(f"{x:.2f}" for x in np.bincount((t // 500).astype(int), minlength=4)[:4] / 0.5 / B.N) + " Hz")
    for sense in ["looming", "sugar", "female", "flicker"]:
        idx, rate = B.SENSES[sense][1], np.asarray(B.SENSES[sense][2], float) * gain(state, sense)
        _, i = A.run(net, bg + [(idx, rate)], t_run=500, **run)
        r = rates(i, 500)
        if sense == "looming":
            line.append(f"GF {r[R['gf']].round().astype(int).tolist()} TTMn {r[R['ttmn']].round().astype(int).tolist()}")
        elif sense == "sugar":
            line.append(f"MN9 {r[R['mn9']].round().astype(int).tolist()}")
        elif sense == "female":
            line.append(f"pIP10 {r[R['pip10']].round().astype(int).tolist()}")
        else:
            line.append(f"visual >2 Hz {int(((r > 2) & VIS).sum())}")
    print(" | ".join(line), flush=True)
