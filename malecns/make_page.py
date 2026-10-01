"""Derive the MaleCNS live page from the FlyWire live page (../live/page.html) -> live/page.html + live/index.html."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
src = (HERE.parent / "live" / "page.html").read_text(encoding="utf-8")
s = src


def rep(a, b, count=1):
    global s
    assert a in s, "missing: " + a[:90]
    s = s.replace(a, b, count)


# ---------- text ----------
rep("<title>Live Fly Brain</title>", "<title>Live Male Fly CNS</title>")
rep('<div class="eyebrow">Live Fly Brain</div>', '<div class="eyebrow">Live Male Fly CNS</div>')
rep("Loading the connectome: 139,000 neurons and 2.7 million connections…", "Loading the male connectome: about 165,000 neurons of the brain and nerve cord…")
rep("<h1>Live Fly Brain</h1>", "<h1>Live Male Fly CNS</h1>")
rep("All 139,000 neurons of the fruit fly brain (FlyWire connectome) are simulated right in your browser. Pick a sense and watch the signal travel through the brain.",
    "The whole central nervous system of a male fruit fly (MaleCNS connectome): brain plus nerve cord, simulated right in your browser. Pick a state and a sense, and watch the signal travel from the senses to the muscles.")
rep('aria-label="3D model of the Drosophila brain"', 'aria-label="3D model of the male Drosophila central nervous system"')
rep("Open neuron in FlyWire Codex ↗", "Open neuron in neuPrint ↗")

# ---------- colours for the two extra groups; 10 groups in shaders ----------
rep("--g-visual: #5cc8ff; --g-descending: #45e0cf; --g-motor: #ff5e57; --g-central: #c3cde0;",
    "--g-visual: #5cc8ff; --g-descending: #45e0cf; --g-motor: #ff5e57; --g-central: #c3cde0;\n  --g-ascending: #c6e86a; --g-vnc: #7f9dff;")
rep("uniform vec3 uColors[9];", "uniform vec3 uColors[10];", 2)

# ---------- state selector ----------
rep('  <div class="senses" id="senses"></div>',
    '''  <div class="statebox">
    <div class="eyebrow">Fly state</div>
    <div class="seg" id="states" role="group" aria-label="Fly state">
      <button type="button" id="state-flight" aria-pressed="false">Flying</button>
      <button type="button" id="state-sitting" aria-pressed="false">Sitting</button>
      <button type="button" id="state-quiet" aria-pressed="true">Reaction only</button>
    </div>
    <p class="hint" id="stateNote"></p>
  </div>
  <div class="senses" id="senses"></div>''')
rep(".hint { color: var(--muted); font-size: 12px; margin: 0; }",
    ".hint { color: var(--muted); font-size: 12px; margin: 0; }\n.statebox { display: grid; gap: 6px; }\n#stateNote { min-height: 2.6em; }")

# ---------- readouts: generic list built in JS ----------
rep('''  <div class="readouts">
    <div class="readout" id="ro-gf"><span class="t">Escape neuron DNp01</span><span class="v" id="gfv">0 / 0 Hz</span><span class="s" id="gfs">Resting</span></div>
    <div class="readout eat" id="ro-mn"><span class="t">Swallowing neurons MN9</span><span class="v" id="mnv">0 / 0 Hz</span><span class="s" id="mns">Resting</span></div>
  </div>''', '  <div class="readouts" id="readouts"></div>')

# ---------- loading ----------
rep('''    load("net_indptr.bin", Int32Array), load("net_indices.bin", Int32Array), load("net_w.bin", Int16Array),''',
    '''    load("net_indptr.bin", Int32Array), load("net_indices1.bin", Int32Array), load("net_w.bin", Int16Array),''')
rep('''    load("mesh_verts.bin", Int16Array), load("mesh_faces.bin", Uint16Array),
  ]);''', '''    load("mesh_verts.bin", Int16Array), load("mesh_faces.bin", Uint16Array), load("net_indices2.bin", Int32Array),
  ]);''')
rep("const [indptr, indices, wts, POS, TYPE, CLASS, SMALL, ROOT, MV, MF] = files;",
    '''const [indptr, ind1, wts, POS, TYPE, CLASS, SMALL, ROOT, MV, MF, ind2] = files;
const indices = new Int32Array(ind1.length + ind2.length); indices.set(ind1); indices.set(ind2, ind1.length);''')
rep("const GROUP = new Uint8Array(N), SUPER = new Uint8Array(N), NT = new Uint8Array(N), SIDE = new Uint8Array(N);\nfor (let i = 0; i < N; i++) { SUPER[i] = SMALL[i * 4]; NT[i] = SMALL[i * 4 + 1]; SIDE[i] = SMALL[i * 4 + 2]; GROUP[i] = SMALL[i * 4 + 3]; }",
    "const GROUP = new Uint8Array(N), SUPER = new Uint8Array(N), NT = new Uint8Array(N), SIDE = new Uint8Array(N), DIMO = new Uint8Array(N);\nfor (let i = 0; i < N; i++) { SUPER[i] = SMALL[i * 5]; NT[i] = SMALL[i * 5 + 1]; SIDE[i] = SMALL[i * 5 + 2]; GROUP[i] = SMALL[i * 5 + 3]; DIMO[i] = SMALL[i * 5 + 4]; }")

# ---------- labels ----------
rep('''const SUPER_RU = { sensory: "sensory", sensory_ascending: "sensory ascending", central: "central", motor: "motor",
  descending: "descending", ascending: "ascending", optic: "optic lobe", visual_projection: "visual projection",
  visual_centrifugal: "visual centrifugal", endocrine: "endocrine" };''',
    '''const SUPER_RU = { cb_intrinsic: "central brain", ol_intrinsic: "optic lobe", vnc_intrinsic: "nerve cord interneuron",
  cb_sensory: "sensory (head)", vnc_sensory: "sensory (body)", ol_sensory: "photoreceptor", sensory_ascending: "sensory ascending",
  descending_neuron: "descending", ascending_neuron: "ascending", cb_motor: "motor (head)", vnc_motor: "motor (body)",
  vnc_efferent: "efferent (body)", visual_projection: "visual projection", visual_centrifugal: "visual centrifugal" };''')
rep('dopamine: "dopamine", serotonin: "serotonin", octopamine: "octopamine" };',
    'dopamine: "dopamine", serotonin: "serotonin", octopamine: "octopamine", histamine: "histamine (inhibitory)" };')
rep('const SIDE_RU = ["—", "left hemisphere", "right hemisphere", "midline"];', 'const SIDE_RU = ["—", "left side", "right side", "midline"];')
rep('sound: "Johnston\'s organ in the antenna", heat: "antennal thermosensors" };',
    'sound: "Johnston\'s organ in the antenna", heat: "antennal thermosensors", courtship: "male-specific P1 neurons" };')
rep('const DANGER = new Set(["co2", "looming", "heat"]);', 'const DANGER = new Set(["co2", "looming", "heat"]), MALE = new Set(["courtship"]);')
rep('''${DANGER.has(key) ? ' <span class="tag">danger</span>' : ""}''',
    '''${DANGER.has(key) ? ' <span class="tag">danger</span>' : MALE.has(key) ? ' <span class="tag male">male</span>' : ""}''')
rep(".sense[aria-pressed=\"true\"]", ".sense .tag.male { color: var(--g-mb); border-color: color-mix(in srgb, var(--g-mb) 45%, transparent); }\n.sense[aria-pressed=\"true\"]")

# ---------- model parameters come from meta (calibrated for MaleCNS) ----------
rep("const refrSteps = 22, delaySteps = 18, wSyn = 0.275, dA = 8, da = Math.exp(-dt / 300);",
    "const refrSteps = 22, delaySteps = 18; let wSyn = 0.275, dA = 8, da = Math.exp(-dt / 300);")
rep("    N = m.N; indptr = m.indptr;", "    wSyn = m.wsyn; dA = m.dA; da = Math.exp(-dt / m.tauA);\n    N = m.N; indptr = m.indptr;")
rep('worker.postMessage({ type: "init", N, indptr, indices, w: wts, al: meta.al });',
    'worker.postMessage({ type: "init", N, indptr, indices, w: wts, al: meta.al, wsyn: meta.wsyn, dA: meta.dA, tauA: meta.tauA });')
rep("Olfactory neuron fatigue (without it the antennal lobe gets stuck in a loop)",
    "Neuron fatigue in the antennal lobe and ascending neurons (without it these circuits get stuck in a loop)")

# ---------- states ----------
rep('''function setSeg(ids, on) {''', '''const STATE_NOTE = {
  flight: "Background: front-to-back optic flow, wind on the antennae, haltere and wing sensors.",
  sitting: "Background: leg joint and load sensors (the fly is standing).",
  quiet: "No background input: the nervous system is silent until a stimulus arrives.",
};
let fstate = "quiet";
function applyState(k) {
  for (const [sk, streams] of Object.entries(meta.states)) streams.forEach((_, j) => worker.postMessage({ type: "stim", key: `state:${sk}:${j}`, on: false }));
  meta.states[k].forEach((st, j) => worker.postMessage({ type: "stim", key: `state:${k}:${j}`, on: true, idx: st.idx, rate: st.rate, ms: 0 }));
  fstate = k; setSeg(["state-flight", "state-sitting", "state-quiet"], "state-" + k); $("stateNote").textContent = STATE_NOTE[k];
}
["flight", "sitting", "quiet"].forEach(k => $("state-" + k).onclick = () => applyState(k));
$("stateNote").textContent = STATE_NOTE.quiet;
function setSeg(ids, on) {''')
rep('''  worker.postMessage({ type: "reset" }); actArr.fill(0); simStep = 0; recent.length = 0;''',
    '''  worker.postMessage({ type: "reset" }); actArr.fill(0); simStep = 0; recent.length = 0; applyState(fstate);''')

# ---------- readouts ----------
rep('''const isGF = new Uint8Array(N), isMN = new Uint8Array(N); meta.gf.forEach(i => isGF[i] = 1); meta.mn9.forEach(i => isMN[i] = 1);''',
    '''const READOUTS = [
  { key: "gf", label: "Escape command DNp01 (giant fiber)", on: "Escape command sent", th: 60, cls: "" },
  { key: "ttmn", label: "Jump muscle motor neuron TTMn", on: "Leg jump muscle fires: the fly jumps", th: 40, cls: "" },
  { key: "mn9", label: "Swallowing motor neurons MN9", on: "Proboscis is swallowing", th: 40, cls: "eat" },
  { key: "pip10", label: "Song command pIP10", on: "Song command sent to the wings", th: 30, cls: "song" },
  { key: "wingmn", label: "Wing motor neurons", on: "Wing muscles are active", th: 3, cls: "song", count: true },
  { key: "legmn", label: "Leg motor neurons", on: "Leg muscles are active", th: 5, cls: "eat", count: true },
];
const roOf = new Map();  // neuron -> readouts it belongs to (TTMn is also a wing motor neuron)
READOUTS.forEach((r, k) => {
  r.idx = meta.read[r.key] || []; r.idx.forEach(i => { if (!roOf.has(i)) roOf.set(i, []); roOf.get(i).push(k); });
  const d = document.createElement("div"); d.className = "readout " + r.cls;
  d.innerHTML = `<span class="t">${r.label}</span><span class="v">—</span><span class="s">Resting</span>`;
  $("readouts").append(d); r.el = d; r.v = d.querySelector(".v"); r.s = d.querySelector(".s");
});''')
rep(".readout.on.eat {", ".readout.on.song { border-color: var(--g-mb); background: color-mix(in srgb, var(--g-mb) 10%, transparent); }\n.readout.on.eat {")
rep('''  let gfL = 0, gfR = 0, mnL = 0, mnR = 0;
  for (const r of recent) for (const i of r.spikes) {
    if (mark[i] !== markGen) { mark[i] = markGen; counts[GROUP[i]]++; }
    if (isGF[i]) SIDE[i] === 1 ? gfL++ : gfR++;
    if (isMN[i]) SIDE[i] === 1 ? mnL++ : mnR++;
  }''', '''  const roL = new Float64Array(READOUTS.length), roR = new Float64Array(READOUTS.length), roN = new Uint32Array(READOUTS.length);
  for (const r of recent) for (const i of r.spikes) {
    const first = mark[i] !== markGen;
    if (first) { mark[i] = markGen; counts[GROUP[i]]++; }
    const ks = roOf.get(i);
    if (ks) for (const k of ks) { SIDE[i] === 1 ? roL[k]++ : roR[k]++; if (first) roN[k]++; }
  }''')
rep('''  $("gfv").textContent = `${hz(gfL)} / ${hz(gfR)} Hz`; $("mnv").textContent = `${hz(mnL)} / ${hz(mnR)} Hz`;
  const gfOn = hz(gfL) + hz(gfR) > 60, mnOn = hz(mnL) + hz(mnR) > 40;
  $("ro-gf").classList.toggle("on", gfOn); $("gfs").textContent = gfOn ? "Command: jump and take off" : "Resting";
  $("ro-mn").classList.toggle("on", mnOn); $("mns").textContent = mnOn ? "Proboscis is swallowing" : "Resting";''',
    '''  READOUTS.forEach((r, k) => {
    let on;
    if (r.count) { r.v.textContent = `${roN[k]} of ${r.idx.length} firing`; on = roN[k] >= r.th; }
    else { r.v.textContent = `${hz(roL[k])} / ${hz(roR[k])} Hz`; on = hz(roL[k]) + hz(roR[k]) > r.th; }
    r.el.classList.toggle("on", on); r.s.textContent = on ? r.on : "Resting";
  });''')

# ---------- card ----------
rep('''<dt>Transmitter</dt><dd>${d.nt}</dd><dt>Side</dt>''',
    '''<dt>Transmitter</dt><dd>${d.nt}</dd>${DIMO[i] ? `<dt>Sex</dt><dd>${DIMO[i] === 1 ? "male-specific neuron" : "sexually dimorphic"}</dd>` : ""}<dt>Side</dt>''')
rep('''$("cardLink").href = `https://codex.flywire.ai/app/cell_details?root_id=${ROOT[i]}&data_version=783`;''',
    '''$("cardLink").href = `https://neuprint.janelia.org/view?bodyid=${ROOT[i]}&dataset=male-cns%3Av1.0`;''')

# neurons driven by the state background flash dimly, so responses to the stimulus stand out
rep("  for (const s of pendingSpikes) for (const i of s) actArr[i] = 1;",
    "  for (const s of pendingSpikes) for (const i of s) actArr[i] = stateIn[i] ? Math.max(actArr[i], 0.25) : 1;")
rep('let fstate = "quiet";', 'let fstate = "quiet";\nconst stateIn = new Uint8Array(N); Object.values(meta.states).forEach(v => v.forEach(st => st.idx.forEach(i => stateIn[i] = 1)));')

# "Reaction only" must start as a blank slate: no demo pulse on load
rep('if (m.type === "ready") { $("loader").remove(); toggleSense("looming"); }', 'if (m.type === "ready") { $("loader").remove(); }')


# the whole CNS spans more screen than the female brain: larger, slightly brighter dots keep the same dense look
rep("vA = mix(0.16, 1.0, a); s = mix(2.2, 7.0, a);", "vA = mix(0.3, 1.0, a); s = mix(6.0, 12.0, a);")

# glow halo: active neurons get a large soft sprite, so dense active regions merge into one glowing blob
rep("scene.add(points);", """scene.add(points);
const halo = new THREE.Points(pgeo, new THREE.ShaderMaterial({
  uniforms, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  vertexShader: `
    attribute float act; attribute float grp;
    uniform float uScale, uMode; uniform vec3 uColors[10];
    varying vec3 vCol; varying float vA;
    void main() {
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      gl_Position = projectionMatrix * mv;
      float a = uMode < 0.5 ? clamp(act, 0.0, 1.0) : 0.0;
      vCol = uColors[int(grp)]; vA = a * 0.09;
      gl_PointSize = a > 0.03 ? 30.0 * uScale / -mv.z : 0.0;
    }`,
  fragmentShader: `
    varying vec3 vCol; varying float vA;
    void main() { float r = length(gl_PointCoord - 0.5); if (r > 0.5) discard;
      float f = 1.0 - r * 2.0; gl_FragColor = vec4(vCol, vA * f * f); }`,
}));
scene.add(halo);""")

# optional stricter transmitter rules (off by default): per-presynaptic factor in the worker
rep('<label class="check"><input type="checkbox" id="adapt" checked>',
    '<label class="check"><input type="checkbox" id="strict"> Stricter transmitter rules: unknown transmitters stay silent, antennal-lobe local neurons inhibit (fewer neurons respond)</label>\n  <label class="check"><input type="checkbox" id="adapt" checked>')
rep("    const i = arr[q]; if (silenced[i]) continue;\n    for (let k = indptr[i], e = indptr[i + 1]; k < e; k++) { const j = indices[k]; g[j] += W[k];",
    "    const i = arr[q]; const fi = fac[i]; if (silenced[i] || fi === 0) continue;\n    for (let k = indptr[i], e = indptr[i + 1]; k < e; k++) { const j = indices[k]; g[j] += W[k] * fi;")
rep("    silenced = new Uint8Array(N); isStim = new Uint8Array(N);", "    silenced = new Uint8Array(N); isStim = new Uint8Array(N); fac = new Float32Array(N).fill(1);")
rep("let N, indptr,", "let fac, N, indptr,")
rep('  else if (m.type === "adapt") adapt = m.on;',
    '  else if (m.type === "adapt") adapt = m.on;\n  else if (m.type === "strict") { fac.fill(1); if (m.on) { for (const i of m.zero) fac[i] = 0; for (const i of m.neg) fac[i] = -1; } }')
rep('$("adapt").onchange = e =>', '$("strict").onchange = e => worker.postMessage({ type: "strict", on: e.target.checked, zero: meta.strict.zero, neg: meta.strict.neg });\n$("adapt").onchange = e =>')

# realistic transmitter rules on by default (Shiu et al.'s original rules remain one click away)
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

# ---- v2: adaptation everywhere, multi-rate senses, vision/female labels, free rotation ----
rep('if (adapt && inAL[i]) a[i] += dA;',
    'if (adapt) a[i] += inAL[i] ? dA : dAall;')
rep('let spontP = 0;',
    'let spontP = 0, dAall = 0;')
rep('wSyn = m.wsyn; dA = m.dA;',
    'wSyn = m.wsyn; dA = m.dA; dAall = m.dAall || 0;')
rep('wsyn: meta.wsyn, dA: meta.dA,',
    'wsyn: meta.wsyn, dA: meta.dA, dAall: meta.dAall,')
rep('Neuron fatigue in the antennal lobe and ascending neurons (without it these circuits get stuck in a loop)',
    'Neuron fatigue: mild in every neuron, strong in the antennal lobe and ascending neurons (without it activity keeps building up)')
rep('    if (m.on) stims.set(m.key, { idx: m.idx, p: m.rate * dt / 1000, until: m.ms > 0 ? step + Math.round(m.ms / dt) : -1 });',
    '    if (m.on) stims.set(m.key, { idx: m.idx, p: m.rates ? Float32Array.from(m.rates, r => r * (m.mult || 1) * dt / 1000) : m.rate * dt / 1000,\n      base: m.rates || null, until: m.ms > 0 ? step + Math.round(m.ms / dt) : -1 });')
rep('  for (const s of stims.values()) for (const i of s.idx) { if (!isStim[i]) { ids.push(i); ps.push(s.p); } isStim[i] = 1; }',
    '  for (const s of stims.values()) s.idx.forEach((i, j) => { if (!isStim[i]) { ids.push(i); ps.push(typeof s.p === "number" ? s.p : s.p[j]); } isStim[i] = 1; });')
rep('else if (m.type === "rate") { for (const [k, r] of Object.entries(m.rates)) { const s = stims.get(k); if (s) s.p = r * dt / 1000; } rebuildStims(); }',
    'else if (m.type === "rate") { for (const [k, r] of Object.entries(m.rates)) { const s = stims.get(k); if (!s) continue;\n    s.p = s.base ? Float32Array.from(s.base, x => x * (m.mult || 1) * dt / 1000) : r * dt / 1000; } rebuildStims(); }')
rep('  worker.postMessage({ type: "stim", key, on: true, idx, rate: base * gainMul, ms: holdMode ? 0 : 100 });',
    '  worker.postMessage({ type: "stim", key, on: true, idx, rate: base * gainMul, rates: meta.senses[key]?.rates, mult: gainMul, ms: holdMode ? 0 : 100 });')
rep('  worker.postMessage({ type: "rate", rates });',
    '  worker.postMessage({ type: "rate", rates, mult: gainMul });')
rep('const DANGER = new Set(["co2", "looming", "heat"]), MALE = new Set(["courtship"]);',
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


# turn the whole nervous system over (180 degrees about the front-back axis): the user's chosen upright view
rep("const indices = new Int32Array(ind1.length + ind2.length); indices.set(ind1); indices.set(ind2, ind1.length);",
    "const indices = new Int32Array(ind1.length + ind2.length); indices.set(ind1); indices.set(ind2, ind1.length);\n"
    "for (let i = 0; i < POS.length; i += 3) { POS[i + 1] = -POS[i + 1]; POS[i + 2] = -POS[i + 2]; }\n"
    "for (let i = 0; i < MV.length; i += 3) { MV[i + 1] = -MV[i + 1]; MV[i + 2] = -MV[i + 2]; }")

# camera: the fly lies belly-down on the x-y plane (z = its back); look at it from above and slightly in front
rep("""const R = pgeo.boundingSphere.radius, C0 = pgeo.boundingSphere.center;
controls.target.copy(C0);
camera.position.set(C0.x, C0.y + R * 0.1, C0.z + R * 2.15);""", """const R = pgeo.boundingSphere.radius;
const clipU = { value: 1e9 };  // nerve-cord switch: everything behind this x (the neck) is hidden
const C0 = new THREE.Vector3();
let box = [0, 0, 0, 0];
function measureBox() {
  // bulk of the visible neurons (1st-99th percentile), ignoring a few sensory cells out in the limbs
  const xs = [], ys = [];
  for (let i = 0; i < POS.length; i += 21) if (POS[i] <= clipU.value) { xs.push(POS[i]); ys.push(POS[i + 1]); }
  xs.sort((a, b) => a - b); ys.sort((a, b) => a - b);
  const q = (a, f) => a[Math.floor(f * (a.length - 1))];
  box = [q(xs, 0.01), q(xs, 0.99), q(ys, 0.01), q(ys, 0.99)];
  C0.set((box[0] + box[1]) / 2, (box[2] + box[3]) / 2, 0);
}
camera.up.set(0, 0, 1);
function frame() {
  measureBox();
  const t = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
  const asp = camera.aspect > 0 ? camera.aspect : 16 / 9;  // aspect is NaN while the page is hidden (zero height)
  const d = Math.max((box[1] - box[0]) / 2 / (t * asp), (box[3] - box[2]) / 2 / t) * 1.75;  // extra room: the side panels cover the screen edges
  controls.target.copy(C0);
  camera.position.set(C0.x, C0.y - d * 0.62, C0.z + d * 0.8);
  controls.update();
}""")
rep('addEventListener("resize", resize); resize();', 'addEventListener("resize", resize); resize();\nframe();\n// the page may load hidden (zero height): frame again once it has a real size, unless the user already moved the view\nlet userMoved = false; controls.addEventListener("start", () => userMoved = true);\naddEventListener("resize", () => { if (!userMoved && innerHeight > 0) frame(); });\nwindow.flyView = { camera, controls, C0, scene, points, halo, shapes, uniforms, renderer };')

# 3) nerve-cord switch: hide it behind the neck and take it out of the simulation
rep('<label class="check"><input type="checkbox" id="strict"',
    '<label class="check"><input type="checkbox" id="vnc" checked> Include the nerve cord (the body part behind the neck)</label>\n  <label class="check"><input type="checkbox" id="strict"')
rep("uniform float uScale, uMode; uniform vec3 uColors[10]; uniform vec3 uHop[6];",
    "uniform float uScale, uMode, uClipX; uniform vec3 uColors[10]; uniform vec3 uHop[6];")
rep("      gl_PointSize = max(1.0, s * uScale / -mv.z);\n    }",
    "      gl_PointSize = max(1.0, s * uScale / -mv.z);\n      if (position.x > uClipX) { gl_PointSize = 0.0; vA = 0.0; }\n    }")
rep("    uniform float uScale, uMode; uniform vec3 uColors[10];\n    varying vec3 vCol; varying float vA;",
    "    uniform float uScale, uMode, uClipX; uniform vec3 uColors[10];\n    varying vec3 vCol; varying float vA;")
rep("      gl_PointSize = a > 0.03 ? 30.0 * uScale / -mv.z : 0.0;",
    "      gl_PointSize = a > 0.03 && position.x <= uClipX ? 30.0 * uScale / -mv.z : 0.0;")
rep("uniform sampler2D uAct; uniform float uK, uMode; uniform vec3 uColors[10]; uniform vec3 uHop[6];",
    "uniform sampler2D uAct; uniform float uK, uMode, uClipX; uniform vec3 uColors[10]; uniform vec3 uHop[6];")
rep("      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);\n    }`,\n  fragmentShader: `\n    varying vec3 vN;",
    "      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);\n      if (position.x > uClipX) vA = 0.0;\n    }`,\n  fragmentShader: `\n    varying vec3 vN;")
rep("uniforms: { uAct: { value: actTex }, uK: { value: K }, uMode: uniforms.uMode,",
    "uniforms: { uAct: { value: actTex }, uK: { value: K }, uMode: uniforms.uMode, uClipX: uniforms.uClipX,")
rep("const uniforms = { uScale: { value: 1 }, uMode: { value: 0 },", "const uniforms = { uScale: { value: 1 }, uMode: { value: 0 }, uClipX: { value: 1e9 },")
# worker: excluded neurons neither receive nor send
rep("const i = arr[q]; const fi = fac[i]; if (silenced[i] || fi === 0) continue;",
    "const i = arr[q]; const fi = fac[i]; if (silenced[i] || fi === 0 || excl[i]) continue;")
rep("const j = indices[k]; g[j] += W[k] * fi;", "const j = indices[k]; if (excl[j]) continue; g[j] += W[k] * fi;")
rep("fac = new Float32Array(N).fill(1);", "fac = new Float32Array(N).fill(1); excl = new Uint8Array(N);")
rep("let fac, N, indptr,", "let excl, fac, N, indptr,")
rep('  else if (m.type === "strict")', '  else if (m.type === "exclude") { for (const i of m.idx) excl[i] = m.on ? 1 : 0; }\n  else if (m.type === "strict")')
rep('$("strict").onchange = e =>', """$("vnc").onchange = e => {
  const on = e.target.checked;
  uniforms.uClipX.value = clipU.value = on ? 1e9 : meta.neckX;
  worker.postMessage({ type: "exclude", idx: meta.vnc, on: !on });
  READOUTS.forEach(r => { if (["ttmn", "wingmn", "legmn"].includes(r.key)) r.el.style.opacity = on ? "" : "0.4"; });
  frame();
};
$("strict").onchange = e =>""")
# hovering/picking ignores hidden neurons
rep("    if (viewMode === 1 && hopArr[i] > 250) continue;", "    if (viewMode === 1 && hopArr[i] > 250) continue;\n    if (POS[i * 3] > uniforms.uClipX.value) continue;")

# default view: straight from above (brain left, nerve cord right, optic lobes symmetric) + a "Reset view" button
rep("camera.up.set(0, 0, 1);", "")
rep("  const d = Math.max((box[1] - box[0]) / 2 / (t * asp), (box[3] - box[2]) / 2 / t) * 1.75;  // extra room: the side panels cover the screen edges",
    """  // front view from slightly above: optic lobes left and right, the nerve cord trailing back behind the brain
  const d = Math.max((box[3] - box[2]) / 2 / (t * asp), (box[1] - box[0]) * 0.3 / t) * 1.9;""")
rep("  camera.position.set(C0.x, C0.y - d * 0.62, C0.z + d * 0.8);",
    """  camera.up.set(0, 0, DORSAL);
  camera.position.set(C0.x - d * 0.84, C0.y, C0.z + DORSAL * d * 0.54);""")
# after the page's 180-degree turn the fly's back points along -z
rep("function frame() {", "const DORSAL = -1;  // after the page's 180-degree turn the fly's back points along -z: keep the back up\nfunction frame() {")
# a low, three-quarter front view: from high above the nerve cord (behind and BELOW the brain) was drawn above it
rep("  camera.position.set(C0.x - d * 0.84, C0.y, C0.z + DORSAL * d * 0.54);",
    "  camera.position.set(C0.x - d * 0.9, C0.y - d * 0.38, C0.z + DORSAL * d * 0.1);")
rep('  <button type="button" class="btn" id="reset">Reset</button>',
    """  <button type="button" class="btn" id="reset">Reset</button>
  <button type="button" class="btn" id="resetView">Reset view</button>""")
rep('$("reset").onclick = () => {', """$("resetView").onclick = () => frame();
$("reset").onclick = () => {""")

# tissue shape: 270,000 sampled synapses fill the neuropil (neuromere bulges, oesophageal foramen, nerve roots)
rep("""load("net_indices2.bin", Int32Array),
  ]);""", """load("net_indices2.bin", Int32Array), load("neuropil_pos.bin", Float32Array),
  ]);""")
rep("MV, MF, ind2] = files;", "MV, MF, ind2, NP] = files;")
rep("for (let i = 0; i < MV.length; i += 3) { MV[i + 1] = -MV[i + 1]; MV[i + 2] = -MV[i + 2]; }",
    """for (let i = 0; i < MV.length; i += 3) { MV[i + 1] = -MV[i + 1]; MV[i + 2] = -MV[i + 2]; }
for (let i = 0; i < NP.length; i += 3) { NP[i + 1] = -NP[i + 1]; NP[i + 2] = -NP[i + 2]; }""")
rep("scene.add(halo);", """scene.add(halo);
const npGeo = new THREE.BufferGeometry();
npGeo.setAttribute("position", new THREE.BufferAttribute(NP, 3));
const neuropil = new THREE.Points(npGeo, new THREE.ShaderMaterial({
  uniforms, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  vertexShader: `
    uniform float uScale, uClipX;
    varying float vA;
    void main() {
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      gl_Position = projectionMatrix * mv;
      gl_PointSize = max(1.0, 3.2 * uScale / -mv.z);
      vA = position.x > uClipX ? 0.0 : 1.0;
    }`,
  fragmentShader: `
    varying float vA;
    void main() { float r = length(gl_PointCoord - 0.5); if (r > 0.5) discard;
      gl_FragColor = vec4(0.42, 0.52, 0.72, 0.16 * vA * (1.0 - 2.0 * r)); }`,
}));
scene.add(neuropil);""")
rep('<label class="check"><input type="checkbox" id="shapes" checked>',
    '<label class="check"><input type="checkbox" id="neuropil" checked> Tissue shape (a sample of 270,000 synapses)</label>\n  <label class="check"><input type="checkbox" id="shapes" checked>')
rep('$("shapes").onchange = e =>', '$("neuropil").onchange = e => neuropil.visible = e.target.checked;\n$("shapes").onchange = e =>')

# the nerve cord has 4-6x fewer points per volume than the brain: draw its resting dots and tissue brighter
rep("uClipX: { value: 1e9 },", "uClipX: { value: 1e9 }, uNeck: { value: meta.neckX },")
rep("uniform float uScale, uMode, uClipX; uniform vec3 uColors[10]; uniform vec3 uHop[6];",
    "uniform float uScale, uMode, uClipX, uNeck; uniform vec3 uColors[10]; uniform vec3 uHop[6];")
rep("      if (position.x > uClipX) { gl_PointSize = 0.0; vA = 0.0; }\n    }",
    "      if (uMode < 0.5 && position.x > uNeck && act < 0.5) vA *= 2.2;\n      if (position.x > uClipX) { gl_PointSize = 0.0; vA = 0.0; }\n    }")
rep("    uniform float uScale, uClipX;\n    varying float vA;", "    uniform float uScale, uClipX, uNeck;\n    varying float vA;")
rep("      vA = position.x > uClipX ? 0.0 : 1.0;", "      vA = position.x > uClipX ? 0.0 : (position.x > uNeck ? 3.0 : 1.0);")

# brain-state slider: reaction only < sleep < resting < walking < flight (states5.py)
rep("""    <div class="seg" id="states" role="group" aria-label="Fly state">
      <button type="button" id="state-flight" aria-pressed="false">Flying</button>
      <button type="button" id="state-sitting" aria-pressed="false">Sitting</button>
      <button type="button" id="state-quiet" aria-pressed="true">Reaction only</button>
    </div>""", """    <input type="range" id="stateRange" min="0" max="4" step="1" value="0" aria-label="Brain state" list="stateTicks">
    <div class="ticks" aria-hidden="true"><span>Reaction<br>only</span><span>Sleep</span><span>Resting</span><span>Walking</span><span>Flying</span></div>""")
rep(".statebox { display: grid; gap: 6px; }",
    ".statebox { display: grid; gap: 6px; }\n#stateRange { width: 100%; accent-color: var(--accent); margin: 2px 0 0; }\n"
    ".ticks { display: grid; grid-template-columns: repeat(5, 1fr); font-size: 11px; color: var(--muted); text-align: center; line-height: 1.2; }\n"
    ".ticks span:first-child { text-align: left; } .ticks span:last-child { text-align: right; }")
rep("""const STATE_NOTE = {
  flight: "Awake and aroused: spontaneous activity everywhere, plus optic flow, wind on the antennae, haltere and wing sensors.",
  sitting: "Awake: spontaneous activity everywhere, plus leg joint and load sensors (the fly is standing).",
  quiet: "No background input: the nervous system is silent until a stimulus arrives.",
};
let fstate = "quiet";""", """const STATE_KEYS = ["reaction", "sleep", "rest", "walk", "flight"];
const STATE_NOTE = {
  reaction: "Blank slate: no background at all, the nervous system stays silent until a stimulus arrives.",
  sleep: "Deep sleep: only rare spontaneous firing, and stimuli act weaker (sleeping flies react less).",
  rest: "Awake but still: spontaneous activity everywhere, plus leg load sensors (the fly is standing).",
  walk: "Walking: more spontaneous activity, leg joint sensors busy, the world slowly streams past the eyes.",
  flight: "Flying, the most aroused state: the whole visual field streams past, plus wind on the antennae, haltere and wing sensors.",
};
let fstate = "reaction";""")
rep('  fstate = k; setSeg(["state-flight", "state-sitting", "state-quiet"], "state-" + k); $("stateNote").textContent = STATE_NOTE[k];',
    '  fstate = k; $("stateRange").value = STATE_KEYS.indexOf(k); $("stateNote").textContent = STATE_NOTE[k];')
rep('["flight", "sitting", "quiet"].forEach(k => $("state-" + k).onclick = () => applyState(k));\n$("stateNote").textContent = STATE_NOTE.quiet;',
    '$("stateRange").oninput = e => applyState(STATE_KEYS[+e.target.value]);\n$("stateNote").textContent = STATE_NOTE.reaction;')
# sleep: stimuli act weaker
rep("  worker.postMessage({ type: \"stim\", key, on: true, idx, rate: base * gainMul, rates: meta.senses[key]?.rates, mult: gainMul, ms: holdMode ? 0 : 100 });",
    "  const g = gainMul * (meta.stateGain?.[fstate] ?? 1);\n"
    "  worker.postMessage({ type: \"stim\", key, on: true, idx, rate: base * g, rates: meta.senses[key]?.rates, mult: g, ms: holdMode ? 0 : 100 });")

rep("on = roN[k] >= r.th; }", "on = roN[k] >= r.th + (READ_BASE[fstate]?.[r.key] || 0); }")
rep("on = hz(roL[k]) + hz(roR[k]) > r.th; }", "on = hz(roL[k]) + hz(roR[k]) > r.th + (READ_BASE[fstate]?.[r.key] || 0); }")
rep("const READOUTS = [", """// usual background level per state (states5.py), added to each readout's threshold
const READ_BASE = { rest: { wingmn: 8, legmn: 5 }, walk: { mn9: 30, wingmn: 20, legmn: 20, gf: 10 }, flight: { mn9: 30, wingmn: 20, legmn: 15, gf: 10 } };
const READOUTS = [""")

# state-dependent reactions (state_react.py): per-neuron threshold shift + per-sense stimulus gain
rep("let spontP = 0, dAall = 0;", "let spontP = 0, dAall = 0, thrS;")
rep("    if (v[i] > vTh && refr[i] <= step && !isStim[i]) {", "    if (v[i] > vTh + thrS[i] && refr[i] <= step && !isStim[i]) {")
rep("fac = new Float32Array(N).fill(1); excl = new Uint8Array(N);", "fac = new Float32Array(N).fill(1); excl = new Uint8Array(N); thrS = new Float32Array(N);")
rep('  else if (m.type === "spont") spontP = m.hz * dt / 1000;', '  else if (m.type === "spont") spontP = m.hz * dt / 1000;\n  else if (m.type === "thr") thrS = m.thr;')
rep("  const g = gainMul * (meta.stateGain?.[fstate] ?? 1);",
    "  const sg = meta.stateGain?.[fstate] || {};\n  const g = gainMul * (sg[key] ?? sg[\"*\"] ?? 1);")
rep('  worker.postMessage({ type: "spont", hz: meta.spont[k] || 0 });',
    """  worker.postMessage({ type: "spont", hz: meta.spont[k] || 0 });
  // threshold shifts: sleep makes every neuron harder to excite, walking/flight raise visual gain,
  // flight gates actions the fly cannot do in the air (jump, swallow, sing)
  const thr = new Float32Array(N), m = meta.stateThr?.[k] || {}, vis = meta.groups.findIndex(gr => gr.key === "visual");
  if (m.all) thr.fill(m.all);
  if (m.visual) for (let i = 0; i < N; i++) if (GROUP[i] === vis) thr[i] += m.visual;
  if (m.gate) for (const key of ["mn9", "ttmn", "pip10", "dpr1"]) for (const i of meta.read[key]) thr[i] += m.gate;
  worker.postMessage({ type: "thr", thr }, [thr.buffer]);""")

# stimulus strength: the user's slider in "Reaction only", set by the brain state everywhere else
rep('  <div class="row"><label for="gain">Stimulus strength</label>', '  <div class="row" id="gainRow"><label for="gain">Stimulus strength</label>')
rep('  const g = gainMul * (sg[key] ?? sg["*"] ?? 1);', '  const g = (fstate === "reaction" ? gainMul : 1) * (sg[key] ?? sg["*"] ?? 1);')
rep('  fstate = k; $("stateRange").value = STATE_KEYS.indexOf(k);', '  $("gainRow").hidden = k !== "reaction";\n  fstate = k; $("stateRange").value = STATE_KEYS.indexOf(k);')
rep('  sleep: "Deep sleep: only rare spontaneous firing, and stimuli act weaker (sleeping flies react less).",',
    '  sleep: "Deep sleep: rare spontaneous firing; every neuron is harder to excite and stimuli arrive weaker, so reactions are faint and no song starts.",')
rep('  rest: "Awake but still: spontaneous activity everywhere, plus leg load sensors (the fly is standing).",',
    '  rest: "Awake but still: spontaneous activity everywhere, leg load sensors on. Normal reactions: jump from a shadow, swallow sugar, sing to a female.",')
rep('  walk: "Walking: more spontaneous activity, leg joint sensors busy, the world slowly streams past the eyes.",',
    '  walk: "Walking: more spontaneous activity, leg sensors busy, the world slowly streams past. Vision is more sensitive; courtship and feeding still possible.",')
rep('  flight: "Flying, the most aroused state: the whole visual field streams past, plus wind on the antennae, haltere and wing sensors.",',
    '  flight: "Flying, the most aroused state: the whole visual field streams past and vision is about twice as sensitive. No jumping (legs tucked), no swallowing, no song (wings busy).",')
rep('  reaction: "Blank slate: no background at all, the nervous system stays silent until a stimulus arrives.",',
    '  reaction: "Blank slate: no background at all, the nervous system stays silent until a stimulus arrives. Set the stimulus strength yourself.",')

# readouts over 100 ms, region counts over the last 20 ms
rep("const WIN = 200;             // steps = 20 ms", "const WIN = 1000;            // steps = 100 ms (readouts); region counts use the last 20 ms\nconst mark20 = new Uint32Array(N);")
rep("""  for (const r of recent) for (const i of r.spikes) {
    const first = mark[i] !== markGen;
    if (first) { mark[i] = markGen; counts[GROUP[i]]++; }""", """  for (const r of recent) { const last20 = r.step >= simStep - 200; for (const i of r.spikes) {
    const first = mark[i] !== markGen;
    if (first) mark[i] = markGen;
    if (last20 && mark20[i] !== markGen) { mark20[i] = markGen; counts[GROUP[i]]++; }""")
rep("    if (ks) for (const k of ks) { SIDE[i] === 1 ? roL[k]++ : roR[k]++; if (first) roN[k]++; }\n  }",
    "    if (ks) for (const k of ks) { SIDE[i] === 1 ? roL[k]++ : roR[k]++; if (first) roN[k]++; }\n  } }")

# motor neurons sustain firing (no fatigue); readout baselines match the higher spontaneous activity (fix3.py)
rep("if (adapt) a[i] += inAL[i] ? dA : dAall;", "if (adapt) a[i] += inAL[i] ? dA : (noAd[i] ? 0 : dAall);")
rep("let spontP = 0, dAall = 0, thrS;", "let spontP = 0, dAall = 0, thrS, noAd;")
rep("    inAL = new Uint8Array(N); for (const i of m.al) inAL[i] = 1;", "    inAL = new Uint8Array(N); for (const i of m.al) inAL[i] = 1;\n    noAd = new Uint8Array(N); for (const i of m.noAdapt || []) noAd[i] = 1;")
rep("dAall: meta.dAall,", "dAall: meta.dAall, noAdapt: meta.noAdapt,")
rep("const READ_BASE = { rest: { wingmn: 8, legmn: 5 }, walk: { mn9: 30, wingmn: 20, legmn: 20, gf: 10 }, flight: { mn9: 30, wingmn: 20, legmn: 15, gf: 10 } };",
    "const READ_BASE = { rest: { mn9: 12, wingmn: 22, legmn: 40, gf: 8 }, walk: { mn9: 25, wingmn: 30, legmn: 50, gf: 10 }, flight: { wingmn: 30, legmn: 45, gf: 12 } };")

# electrical synapses of the escape circuit (gaps.py): instant transmission in the worker, distinct yellow rendering
rep("let spontP = 0, dAall = 0, thrS, noAd;", "let spontP = 0, dAall = 0, thrS, noAd, gaps = [], gapOn = true, gapHits = [];")
rep("  const t = act; act = nxt; nxt = t; nAct = m;", """  const t = act; act = nxt; nxt = t; nAct = m;
  // electrical synapses: a presynaptic spike lifts the partner at once (no 1.8 ms chemical delay)
  if (gapOn) for (let k = 0; k < gaps.length; k++) { const gp = gaps[k];
    if (refr[gp.pre] === step + refrSteps && !silenced[gp.pre] && !excl[gp.post]) {
      v[gp.post] += gp.pulse; if (!inAct[gp.post]) { inAct[gp.post] = 1; act[nAct++] = gp.post; } gapHits.push(k); } }""")
rep("    noAd = new Uint8Array(N); for (const i of m.noAdapt || []) noAd[i] = 1;",
    "    noAd = new Uint8Array(N); for (const i of m.noAdapt || []) noAd[i] = 1;\n    gaps = m.gaps || [];")
rep('  else if (m.type === "exclude")', '  else if (m.type === "gapOn") gapOn = m.on;\n  else if (m.type === "exclude")')
rep("""  const spikes = Int32Array.from(out), spont = Int32Array.from(outSp);
  postMessage({ type: "tick", step, spikes, spont, done, want, active: nAct }, [spikes.buffer, spont.buffer]);""",
    """  const spikes = Int32Array.from(out), spont = Int32Array.from(outSp), gh = Int32Array.from(gapHits); gapHits = [];
  postMessage({ type: "tick", step, spikes, spont, gh, done, want, active: nAct }, [spikes.buffer, spont.buffer, gh.buffer]);""")
rep("noAdapt: meta.noAdapt, tauA: meta.tauA });",
    "noAdapt: meta.noAdapt, tauA: meta.tauA, gaps: (meta.gaps || []).map(g => ({ pre: g.pre, post: g.post, pulse: g.pulse })) });")
rep("    pendingSpikes.push(m.spikes);", "    if (m.gh && m.gh.length) for (const k of m.gh) gapFlash[k] = 1;\n    pendingSpikes.push(m.spikes);")
rep("scene.add(neuropil);", """scene.add(neuropil);
// electrical synapses: a yellow diamond at the contact, dashed yellow bridges to both partners' cell bodies
const GAP_COL = new THREE.Color("#ffd23f");
const gapFlash = new Float32Array((meta.gaps || []).length);
const gapTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d");
  const gr = x.createRadialGradient(32, 32, 2, 32, 32, 30);
  gr.addColorStop(0, "rgba(255,244,180,1)"); gr.addColorStop(0.35, "rgba(255,210,63,0.8)"); gr.addColorStop(1, "rgba(255,210,63,0)");
  x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
  x.strokeStyle = "rgba(255,232,130,1)"; x.lineWidth = 3; x.beginPath(); x.moveTo(32, 5); x.lineTo(59, 32); x.lineTo(32, 59); x.lineTo(5, 32); x.closePath(); x.stroke();
  return new THREE.CanvasTexture(c); })();
const gapGroup = new THREE.Group(); scene.add(gapGroup);
const gapViz = (meta.gaps || []).map(gp => {
  const pos = new THREE.Vector3(gp.pos[0], -gp.pos[1], -gp.pos[2]);  // the same 180-degree turn as the neurons
  const mk = new THREE.Sprite(new THREE.SpriteMaterial({ map: gapTex, transparent: true, depthTest: false, sizeAttenuation: false, opacity: 0.35 }));
  mk.position.copy(pos); mk.scale.set(0.018, 0.018, 1); mk.renderOrder = 10; gapGroup.add(mk);
  const soma = i => new THREE.Vector3(POS[3 * i], POS[3 * i + 1], POS[3 * i + 2]);
  const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints([soma(gp.pre), pos, soma(gp.post)]),
    new THREE.LineDashedMaterial({ color: GAP_COL, dashSize: 6, gapSize: 4, transparent: true, opacity: 0.1, depthTest: false }));
  ln.computeLineDistances(); ln.renderOrder = 9; gapGroup.add(ln);
  return { mk, ln, pos };
});
const gv = new THREE.Vector3();
function pickGap(x, y) {
  let best = -1, bd = 16 * 16;
  gapViz.forEach((g, k) => { if (!gapGroup.visible || g.pos.x > uniforms.uClipX.value) return;
    gv.copy(g.pos).project(camera); if (gv.z > 1) return;
    const d = ((gv.x + 1) / 2 * innerWidth - x) ** 2 + ((1 - gv.y) / 2 * innerHeight - y) ** 2; if (d < bd) { bd = d; best = k; } });
  return best;
}""")
rep("  actTex.needsUpdate = true;\n  if (now - panelT > 120)", """  actTex.needsUpdate = true;
  gapViz.forEach((g, k) => { const f = gapFlash[k]; const vis = g.pos.x <= uniforms.uClipX.value;
    g.mk.visible = g.ln.visible = vis;
    g.mk.material.opacity = 0.35 + 0.5 * f; const sc = 0.018 * (1 + 0.5 * f); g.mk.scale.set(sc, sc, 1);
    g.ln.material.opacity = 0.1 + 0.35 * f; if (f > 0.05) g.ln.material.dashOffset -= realDt * 40;  // dashes run from the escape neuron to its partner
    gapFlash[k] *= decay; });
  if (now - panelT > 120)""")
rep("""    if (mouse) { const i = pick(mouse[0], mouse[1]);
      if (i < 0) tip.hidden = true;""", """    if (mouse) { const gk = pickGap(mouse[0], mouse[1]); const i = gk >= 0 ? -1 : pick(mouse[0], mouse[1]);
      if (gk >= 0) { const gp = meta.gaps[gk];
        tip.innerHTML = `<b style="color:#ffd23f">${gp.label}</b><div class="m">${typeName(gp.pre)} → ${typeName(gp.post)} · ${SIDE_RU[SIDE[gp.pre]]} · surfaces ${gp.gap_um} µm apart. Electrical synapses are invisible in the EM connectome; this one is added from experiments.</div>`;
        tip.hidden = false; tip.style.left = Math.min(mouse[0] + 14, innerWidth - 270) + "px"; tip.style.top = (mouse[1] + 14) + "px"; }
      else if (i < 0) tip.hidden = true;""")
rep('<label class="check"><input type="checkbox" id="neuropil" checked>',
    '<label class="check"><input type="checkbox" id="gapsOn" checked> Show electrical synapses <span style="color:#ffd23f">◆</span> (escape circuit; they keep working when hidden)</label>\n  <label class="check"><input type="checkbox" id="neuropil" checked>')
rep('$("neuropil").onchange = e => neuropil.visible = e.target.checked;',
    '$("neuropil").onchange = e => neuropil.visible = e.target.checked;\n$("gapsOn").onchange = e => { gapGroup.visible = e.target.checked; };  // display only: the synapses keep working')

assert "meta.gf" not in s and "meta.skel" not in s and "flyView = { camera, controls, C0, box" not in s
out = HERE / "live"
out.mkdir(exist_ok=True)
(out / "page.html").write_text(s, encoding="utf-8")
head = '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
(out / "index.html").write_text(head + s.replace("</style>", "</style>\n</head>\n<body>", 1) + "\n</body>\n</html>\n", encoding="utf-8")
print("ok", len(s))
