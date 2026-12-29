"""Leaky integrate-and-fire network (Shiu et al. 2024) with spike-frequency adaptation. Same model as the worker in live/index.html."""
from __future__ import annotations

from collections import deque

import numpy as np


def run(net, stims, t_run=600.0, stim_ms=None, adapt_mask=None, dA=8.0, tau_a=300.0, seed=0, dt=0.1,
        w_syn=0.275, spont_hz=0.0, thr=None, gaps=None):
    """stims: list of (indices, rate in Hz); gaps: (pre, post, pulse mV) arrays. Returns (spike times ms, neuron ids)."""
    rng = np.random.default_rng(seed)
    N = net.n
    W = (net.W * np.float32(w_syn)).tocsr()
    v = np.full(N, -52.0, np.float32)
    g = np.zeros(N, np.float32)
    a = np.zeros(N, np.float32)
    refr = np.zeros(N, np.int64)
    dm, ds, da = (np.float32(np.exp(-dt / tau)) for tau in (20.0, 5.0, tau_a))
    gain = np.float32(1 - dm)
    adapt = np.zeros(N, bool) if adapt_mask is None else adapt_mask
    thr = np.zeros(N, np.float32) if thr is None else thr.astype(np.float32)
    stim_idx = np.concatenate([np.asarray(i) for i, _ in stims]) if stims else np.empty(0, int)
    stim_p = (np.concatenate([np.broadcast_to(np.asarray(r, float) * dt / 1000, (len(i),)) for i, r in stims])
              if stims else np.empty(0))
    is_stim = np.zeros(N, bool)
    is_stim[stim_idx] = True
    steps = int(t_run / dt)
    stim_steps = int((stim_ms if stim_ms is not None else t_run) / dt)
    pending = deque([np.empty(0, np.int64)] * 18)   # 1.8 ms synaptic delay
    ts, ids = [], []
    for step in range(steps):
        arr = pending.popleft()
        if len(arr):
            g += np.asarray(W[arr].sum(axis=0)).ravel()
        ok = refr <= step
        v = np.where(ok, -52 + (v + 52) * dm + (g - a) * gain, v)
        g *= ds
        a *= da
        spk = np.flatnonzero((v > -45 + thr) & ok & ~is_stim)
        if len(spk):
            v[spk] = -52
            g[spk] = 0
            refr[spk] = step + 22
            sa = spk[adapt[spk]]
            a[sa] += dA[sa] if isinstance(dA, np.ndarray) else dA
        if gaps is not None and len(spk):
            hit = np.isin(gaps[0], spk)
            if hit.any():
                np.add.at(v, gaps[1][hit], gaps[2][hit])
        if spont_hz > 0:
            k = rng.binomial(N, spont_hz * dt / 1000)
            if k:
                spk = np.concatenate([spk, rng.integers(0, N, k)])
        if step < stim_steps and len(stim_idx):
            spk = np.concatenate([spk, stim_idx[rng.random(len(stim_idx)) < stim_p]])
        if len(spk):
            ts.append(np.full(len(spk), step * dt, np.float32))
            ids.append(spk)
        pending.append(spk)
    if not ts:
        return np.empty(0), np.empty(0, int)
    return np.concatenate(ts), np.concatenate(ids)


def hz(ids, idx, ms):
    return np.round(np.isin(ids, idx).sum() / len(idx) / (ms / 1000), 0) if len(idx) else 0
