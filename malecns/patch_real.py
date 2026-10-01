"""One-off edit: realistic model by default, vinegar odor, spontaneous activity in sitting/flying states."""
from pathlib import Path

HERE = Path(__file__).parent

# ---------------- build_male.py ----------------
p = HERE / "build_male.py"
s = p.read_text(encoding="utf-8")


def rep(a, b):
    global s
    assert a in s, "missing: " + a[:90]
    s = s.replace(a, b)


rep("W_SYN = 0.275 / 1.6", "W_SYN = 0.275 / 1.45   # realistic.py: with the realistic rules, vinegar -> 5.4 % Kenyon cells (exp. 5-10 %)")
rep('    "fruit": ("Fruit odor", by_type("ORN_DM1", "ORN_DM4"), 100.0),',
    '    # a real odor excites several glomeruli: apple-cider vinegar ~ DM1, DM2, DM4, DP1m, VM2, VA2 (Semmelhack & Wang 2009)\n'
    '    "fruit": ("Food odor (vinegar)", by_type("ORN_DM1", "ORN_DM2", "ORN_DM4", "ORN_DP1m", "ORN_VM2", "ORN_VA2"), 150.0),')
rep("        vnc=[int(i) for i in vnc], neckX=neck_x,",
    "        vnc=[int(i) for i in vnc], neckX=neck_x,\n"
    "        spont={\"flight\": 0.3, \"sitting\": 0.2, \"quiet\": 0.0},   # Hz per neuron; realistic.py: no false jumps/swallowing/song")
p.write_text(s, encoding="utf-8")

# ---------------- make_page.py ----------------
p = HERE / "make_page.py"
s = p.read_text(encoding="utf-8")
anchor = "# camera: the fly lies belly-down"
add = r'''# realistic transmitter rules on by default (Shiu et al.'s original rules remain one click away)
rep('<label class="check"><input type="checkbox" id="strict"> Stricter transmitter rules: unknown transmitters stay silent, antennal-lobe local neurons inhibit (fewer neurons respond)</label>',
    '<label class="check"><input type="checkbox" id="strict" checked> Realistic transmitter rules: unknown transmitters stay silent, antennal-lobe local neurons inhibit. Untick for the original, broader model</label>')
rep('if (m.type === "ready") { $("loader").remove(); }',
    'if (m.type === "ready") { $("loader").remove(); worker.postMessage({ type: "strict", on: $("strict").checked, zero: meta.strict.zero, neg: meta.strict.neg }); }')

# spontaneous activity: in the sitting and flying states every neuron fires now and then on its own
rep("  for (let q = 0; q < spk.length; q++) out.push(spk[q]);",
    "  if (spontP > 0) { let k = 0, L = Math.exp(-N * spontP), pr = rnd(); while (pr > L) { k++; pr *= rnd(); }\n"
    "    for (let q = 0; q < k; q++) { const i = (rnd() * N) | 0; spk.push(i); outSp.push(i); } }\n"
    "  for (let q = 0; q < spk.length; q++) out.push(spk[q]);")
rep("function stepOnce(out) {", "function stepOnce(out, outSp) {")
rep("  const out = []; const t0 = performance.now(); let done = 0;\n  while (done < want) { stepOnce(out); done++;",
    "  const out = [], outSp = []; const t0 = performance.now(); let done = 0;\n  while (done < want) { stepOnce(out, outSp); done++;")
rep('  const spikes = Int32Array.from(out);\n  postMessage({ type: "tick", step, spikes, done, want, active: nAct }, [spikes.buffer]);',
    '  const spikes = Int32Array.from(out), spont = Int32Array.from(outSp);\n  postMessage({ type: "tick", step, spikes, spont, done, want, active: nAct }, [spikes.buffer, spont.buffer]);')
rep('  else if (m.type === "speed") speed = m.speed;', '  else if (m.type === "speed") speed = m.speed;\n  else if (m.type === "spont") spontP = m.hz * dt / 1000;')
rep("let fac, N, indptr,", "let spontP = 0; let fac, N, indptr,")
rep("pendingSpikes.push(m.spikes); recent.push(", "pendingSpikes.push(m.spikes); if (m.spont.length) pendingSpont.push(m.spont); recent.push(")
rep("let pendingSpikes = [],", "let pendingSpont = [], pendingSpikes = [],")
rep("  for (const s of pendingSpikes) for (const i of s) actArr[i] = stateIn[i] ? Math.max(actArr[i], 0.25) : 1;",
    "  for (const s of pendingSpikes) for (const i of s) actArr[i] = stateIn[i] ? Math.max(actArr[i], 0.25) : 1;\n"
    "  for (const s of pendingSpont) for (const i of s) actArr[i] = Math.max(actArr[i] * 0.3, 0.3);  // spontaneous firing: a dim flicker\n"
    "  pendingSpont = [];")
rep("  fstate = k; setSeg(", '  worker.postMessage({ type: "spont", hz: meta.spont[k] || 0 });\n  fstate = k; setSeg(')
rep('  flight: "Background: front-to-back optic flow, wind on the antennae, haltere and wing sensors.",\n  sitting: "Background: leg joint and load sensors (the fly is standing).",',
    '  flight: "Awake and aroused: spontaneous activity everywhere, plus optic flow, wind on the antennae, haltere and wing sensors.",\n  sitting: "Awake: spontaneous activity everywhere, plus leg joint and load sensors (the fly is standing).",')
rep('  sound: "Johnston\'s organ in the antenna", heat: "antennal thermosensors", courtship: "male-specific P1 neurons" };',
    '  sound: "Johnston\'s organ in the antenna", heat: "antennal thermosensors", courtship: "male-specific P1 neurons" };\nSENSE_NOTE.fruit = "6 olfactory glomeruli, like real vinegar";')

'''
s = s.replace(anchor, add + anchor, 1)
p.write_text(s, encoding="utf-8")
print("patched")
