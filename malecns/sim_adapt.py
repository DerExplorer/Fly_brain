"""flypoke's LIF (Shiu et al. 2024) plus spike-frequency adaptation and a timed stimulus.

Mirrors the in-browser worker exactly: a (mV) grows by dA on each spike of an adapting neuron,
decays with tau_a, and is subtracted from the synaptic drive.
"""
from __future__ import annotations

from collections import deque

import numpy as np


def run(net, stims, t_run=600.0, stim_ms=None, adapt_mask=None, dA=8.0, tau_a=300.0, seed=0, dt=0.1, w_syn=0.275, spont_hz=0.0, thr=None, gaps=None, oa=None, oa_trace=None):
    """stims: list of (indices, rate Hz). Returns (spike times ms, neuron ids)."""
    rng = np.random.default_rng(seed)
    N = net.n
    W = (net.W * np.float32(w_syn)).tocsr()
    v = np.full(N, -52.0, np.float32); g = np.zeros(N, np.float32); a = np.zeros(N, np.float32)
    refr = np.zeros(N, np.int64)
    dm = np.float32(np.exp(-dt / 20)); ds = np.float32(np.exp(-dt / 5)); da = np.float32(np.exp(-dt / tau_a)); gain = np.float32(1 - dm)
    adapt = np.zeros(N, bool) if adapt_mask is None else adapt_mask
    stim_idx = np.concatenate([np.asarray(i) for i, _ in stims]) if stims else np.empty(0, int)
    stim_p = np.concatenate([np.broadcast_to(np.asarray(r, float) * dt / 1000, (len(i),)) for i, r in stims]) if stims else np.empty(0)
    is_stim = np.zeros(N, bool); is_stim[stim_idx] = True
    steps = int(t_run / dt); stim_steps = int((stim_ms if stim_ms is not None else t_run) / dt)
    pending = deque([np.empty(0, np.int64)] * 18)
    ts, ids = [], []
    # octopamine: oa = (oa_idx, M, k, m0, tau). M (N x n_oa): share of each neuron's octopaminergic input coming from each
    # OA neuron; level L ~ recent OA firing rate (Hz); excitability: threshold lowered by k * max(0, M L - m0) mV
    thr0 = np.zeros(N, np.float32) if thr is None else thr.astype(np.float32)
    thr = thr0.copy()
    if oa is not None:
        oa_idx, OM, oa_k, oa_m0, oa_tau = oa
        L = np.zeros(len(oa_idx)); pos_in_oa = -np.ones(N, np.int64); pos_in_oa[oa_idx] = np.arange(len(oa_idx))
        oa_decay = np.exp(-1.0 / oa_tau)   # per 1 ms update
    for step in range(steps):
        arr = pending.popleft()
        if len(arr):
            g += np.asarray(W[arr].sum(axis=0)).ravel()
        ok = refr <= step
        v = np.where(ok, -52 + (v + 52) * dm + (g - a) * gain, v)
        g *= ds; a *= da
        spk = np.flatnonzero((v > -45 + thr) & ok & ~is_stim)  # thr: per-neuron threshold shift (mV)
        if len(spk):
            v[spk] = -52; g[spk] = 0; refr[spk] = step + 22
            sa = spk[adapt[spk]]
            a[sa] += dA[sa] if isinstance(dA, np.ndarray) else dA
        if oa is not None:
            if len(spk):
                j = pos_in_oa[spk]; j = j[j >= 0]
                if len(j): np.add.at(L, j, 1000.0 / oa_tau)   # each spike adds 1/tau (s): L tracks the firing rate in Hz
            if step % 10 == 0:
                L *= oa_decay
                thr = thr0 - oa_k * np.maximum(0.0, OM @ L - oa_m0).astype(np.float32)
                if oa_trace is not None: oa_trace.append(float(L.mean()))
        if gaps is not None and len(spk):  # electrical synapses: a presynaptic spike lifts the partner at once (no 1.8 ms chemical delay)
            hit = np.isin(gaps[0], spk)
            if hit.any():
                np.add.at(v, gaps[1][hit], gaps[2][hit])
        if spont_hz > 0:  # spontaneous activity: every neuron fires now and then on its own
            k = rng.binomial(N, spont_hz * dt / 1000)
            if k:
                spk = np.concatenate([spk, rng.integers(0, N, k)])
        if step < stim_steps and len(stim_idx):
            spk = np.concatenate([spk, stim_idx[rng.random(len(stim_idx)) < stim_p]])
        if len(spk):
            ts.append(np.full(len(spk), step * dt, np.float32)); ids.append(spk)
        pending.append(spk)
    if not ts:
        return np.empty(0), np.empty(0, int)
    return np.concatenate(ts), np.concatenate(ids)


def hz(ids, idx, ms):
    return np.round(np.isin(ids, idx).sum() / len(idx) / (ms / 1000), 0) if len(idx) else 0
