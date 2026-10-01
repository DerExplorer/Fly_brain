"""One-off edit: mild adaptation in all neurons, vision + female stimuli (multi-stream senses), free-rotation controls."""
from pathlib import Path

HERE = Path(__file__).parent


def patch(path, pairs):
    p = HERE / path
    s = p.read_text(encoding="utf-8")
    for a, b in pairs:
        assert a in s, f"{path}: missing {a[:80]}"
        s = s.replace(a, b, 1)
    p.write_text(s, encoding="utf-8")


# ---- simulator: per-neuron stimulus rates ----
patch("sim_adapt.py", [
    ("stim_p = np.concatenate([np.full(len(i), r * dt / 1000) for i, r in stims]) if stims else np.empty(0)",
     "stim_p = np.concatenate([np.broadcast_to(np.asarray(r, float) * dt / 1000, (len(i),)) for i, r in stims]) if stims else np.empty(0)"),
])

# ---- build ----
patch("build_male.py", [
    ("ADAPT_DA, ADAPT_TAU = 16.0, 300.0   # spike-frequency adaptation in antennal-lobe and ascending neurons (tune3.py)",
     "ADAPT_DA, ADAPT_TAU = 16.0, 300.0   # spike-frequency adaptation in antennal-lobe and ascending neurons (tune3.py)\n"
     "ADAPT_DA_ALL = 1.0   # mild adaptation in every other neuron: stable awake background, pulses end in ~10-60 ms (stability.py)"),
    ('''    "courtship": ("Courtship drive (P1)", np.intersect1d(by_prefix("pC1"), by(dimorphism="male-specific")), 60.0),
}''', '''    "courtship": ("Courtship drive (P1)", np.intersect1d(by_prefix("pC1"), by(dimorphism="male-specific")), 60.0),
}
# vision and the female: several neuron groups at once (per-neuron rates) -- new_senses*.py
_side = lambda s: np.flatnonzero((col("somaSide") == s).to_numpy())


def _patch_of(types, side, n, seed=0):
    idx = np.intersect1d(by_type(*types), _side(side))
    pos = np.stack([np.asarray(p, float) if p is not None else np.full(3, np.nan) for p in t.somaLocation.to_numpy()[idx]])
    ok = ~np.isnan(pos[:, 0]); idx, pos = idx[ok], pos[ok]
    c = pos[np.random.default_rng(seed).integers(len(idx))]
    return idx[np.argsort(((pos - c) ** 2).sum(1))[:n]]


def _multi(*parts):
    idx = np.concatenate([p[0] for p in parts]); rate = np.concatenate([np.full(len(p[0]), p[1]) for p in parts])
    _, first = np.unique(idx, return_index=True)
    return idx[np.sort(first)], rate[np.sort(first)]


_t45 = ["T4a", "T4b", "T4c", "T4d", "T5a", "T5b", "T5c", "T5d"]
_lc_small = np.intersect1d(by_type("LC11", "LC18"), _side("L"))
_lc_female = np.intersect1d(by_type("LC10a", "LC10b", "LC10c", "LC10d", "LC11", "LC18"), _side("L"))
_ppk_foreleg = np.flatnonzero((col("receptorType").isin(["putative_ppk23", "putative_ppk25"]) & (col("entryNerve") == "ProLN")).to_numpy())
SENSES["flicker"] = ("Vision: light flicker", by_type("L1", "L2", "L3"), 30.0)
SENSES["object"] = ("Vision: moving object (left)", *_multi((_patch_of(_t45, "L", 600), 100.0), (_lc_small, 60.0)))
SENSES["female"] = ("Female nearby (sight + touch)", *_multi((_lc_female, 100.0), (_ppk_foreleg, 150.0)))'''),
    ('''def rates(net, stims, ms=500.0, trials=1):
    import sim_adapt as A
    _, ids = A.run(net, [(np.asarray(i), r) for i, r in stims], t_run=ms, adapt_mask=ADAPT, dA=ADAPT_DA, tau_a=ADAPT_TAU, w_syn=W_SYN)''',
     '''def rates(net, stims, ms=500.0, trials=1):
    import sim_adapt as A
    dA = np.where(ADAPT, ADAPT_DA, ADAPT_DA_ALL).astype(np.float32)
    _, ids = A.run(net, [(np.asarray(i), r) for i, r in stims], t_run=ms, adapt_mask=np.ones(N, bool), dA=dA, tau_a=ADAPT_TAU, w_syn=W_SYN)'''),
    ("        senses={k: dict(label=l, rate=r, idx=[int(i) for i in idx]) for k, (l, idx, r) in SENSES.items()},",
     "        senses={k: dict(label=l, rate=float(np.max(r)), idx=[int(i) for i in idx],\n"
     "                        **({\"rates\": [float(x) for x in r]} if np.ndim(r) else {})) for k, (l, idx, r) in SENSES.items()},\n"
     "        dAall=ADAPT_DA_ALL,"),
])

# ---- page ----
pairs = [
    # mild adaptation everywhere, strong in the loop cores
    ("if (adapt && inAL[i]) a[i] += dA;", "if (adapt) a[i] += inAL[i] ? dA : dAall;"),
    ("let spontP = 0;", "let spontP = 0, dAall = 0;"),
    ("wSyn = m.wsyn; dA = m.dA;", "wSyn = m.wsyn; dA = m.dA; dAall = m.dAall || 0;"),
    ("wsyn: meta.wsyn, dA: meta.dA,", "wsyn: meta.wsyn, dA: meta.dA, dAall: meta.dAall,"),
    ("Neuron fatigue in the antennal lobe and ascending neurons (without it these circuits get stuck in a loop)",
     "Neuron fatigue: mild in every neuron, strong in the antennal lobe and ascending neurons (without it activity keeps building up)"),
    # per-neuron stimulus rates (vision and female senses drive several groups at different rates)
    ("    if (m.on) stims.set(m.key, { idx: m.idx, p: m.rate * dt / 1000, until: m.ms > 0 ? step + Math.round(m.ms / dt) : -1 });",
     "    if (m.on) stims.set(m.key, { idx: m.idx, p: m.rates ? Float32Array.from(m.rates, r => r * (m.mult || 1) * dt / 1000) : m.rate * dt / 1000,\n"
     "      base: m.rates || null, until: m.ms > 0 ? step + Math.round(m.ms / dt) : -1 });"),
    ("  for (const s of stims.values()) for (const i of s.idx) { if (!isStim[i]) { ids.push(i); ps.push(s.p); } isStim[i] = 1; }",
     "  for (const s of stims.values()) s.idx.forEach((i, j) => { if (!isStim[i]) { ids.push(i); ps.push(typeof s.p === \"number\" ? s.p : s.p[j]); } isStim[i] = 1; });"),
    ("else if (m.type === \"rate\") { for (const [k, r] of Object.entries(m.rates)) { const s = stims.get(k); if (s) s.p = r * dt / 1000; } rebuildStims(); }",
     "else if (m.type === \"rate\") { for (const [k, r] of Object.entries(m.rates)) { const s = stims.get(k); if (!s) continue;\n"
     "    s.p = s.base ? Float32Array.from(s.base, x => x * (m.mult || 1) * dt / 1000) : r * dt / 1000; } rebuildStims(); }"),
    ("  worker.postMessage({ type: \"stim\", key, on: true, idx, rate: base * gainMul, ms: holdMode ? 0 : 100 });",
     "  worker.postMessage({ type: \"stim\", key, on: true, idx, rate: base * gainMul, rates: meta.senses[key]?.rates, mult: gainMul, ms: holdMode ? 0 : 100 });"),
    ("  worker.postMessage({ type: \"rate\", rates });", "  worker.postMessage({ type: \"rate\", rates, mult: gainMul });"),
]
p = HERE / "make_page.py"
s = p.read_text(encoding="utf-8")
anchor = "# turn the whole nervous system over"
block = "# ---- v2: adaptation everywhere, multi-rate senses, vision/female labels, free rotation ----\n"
for a, b in pairs:
    block += f"rep({a!r},\n    {b!r})\n"
block += r'''rep('const DANGER = new Set(["co2", "looming", "heat"]), MALE = new Set(["courtship"]);',
    'const DANGER = new Set(["co2", "looming", "heat"]), MALE = new Set(["courtship", "female"]);\n'
    'Object.assign(SENSE_NOTE, { flicker: "lamina neurons L1-L3 of both eyes", object: "motion + small-object detectors", female: "female-tracking vision + foreleg pheromone taste" });')
# swallowing is weaker once every neuron adapts: report it from 8 Hz
rep('{ key: "mn9", label: "Swallowing motor neurons MN9", on: "Proboscis is swallowing", th: 40, cls: "eat" },',
    '{ key: "mn9", label: "Swallowing motor neurons MN9", on: "Proboscis is swallowing", th: 8, cls: "eat" },')
# free rotation: the brain turns the way the mouse drags, whatever its orientation
rep('import { OrbitControls } from "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/controls/OrbitControls.js/+esm";',
    'import { TrackballControls } from "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/controls/TrackballControls.js/+esm";')
rep("const controls = new OrbitControls(camera, canvas);\ncontrols.enableDamping = true; controls.dampingFactor = 0.08;",
    "const controls = new TrackballControls(camera, canvas);\ncontrols.rotateSpeed = 2.2; controls.zoomSpeed = 1.1; controls.panSpeed = 0.6;\ncontrols.dynamicDampingFactor = 0.15;")
rep("  camera.aspect = innerWidth / Math.max(1, innerHeight); camera.updateProjectionMatrix();",
    "  camera.aspect = innerWidth / Math.max(1, innerHeight); camera.updateProjectionMatrix(); controls.handleResize();")

'''
s = s.replace(anchor, block + anchor, 1)
p.write_text(s, encoding="utf-8")
print("patched")
