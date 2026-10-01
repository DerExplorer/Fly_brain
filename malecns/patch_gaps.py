"""One-off edit of make_page.py: electrical synapses (GF -> TTMn, GF -> PSI) in the worker, drawn as yellow markers and dashed bridges."""
from pathlib import Path

p = Path(__file__).parent / "make_page.py"
s = p.read_text(encoding="utf-8")
block = r'''# electrical synapses of the escape circuit (gaps.py): instant transmission in the worker, distinct yellow rendering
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
  const mk = new THREE.Sprite(new THREE.SpriteMaterial({ map: gapTex, transparent: true, depthTest: false, sizeAttenuation: false, opacity: 0.6 }));
  mk.position.copy(pos); mk.scale.set(0.035, 0.035, 1); mk.renderOrder = 10; gapGroup.add(mk);
  const soma = i => new THREE.Vector3(POS[3 * i], POS[3 * i + 1], POS[3 * i + 2]);
  const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints([soma(gp.pre), pos, soma(gp.post)]),
    new THREE.LineDashedMaterial({ color: GAP_COL, dashSize: 6, gapSize: 4, transparent: true, opacity: 0.3, depthTest: false }));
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
    g.mk.material.opacity = 0.55 + 0.45 * f; const sc = 0.035 * (1 + 0.9 * f); g.mk.scale.set(sc, sc, 1);
    g.ln.material.opacity = 0.28 + 0.62 * f; if (f > 0.05) g.ln.material.dashOffset -= realDt * 40;  // dashes run from the escape neuron to its partner
    gapFlash[k] *= decay; });
  if (now - panelT > 120)""")
rep("""    if (mouse) { const i = pick(mouse[0], mouse[1]);
      if (i < 0) tip.hidden = true;""", """    if (mouse) { const gk = pickGap(mouse[0], mouse[1]); const i = gk >= 0 ? -1 : pick(mouse[0], mouse[1]);
      if (gk >= 0) { const gp = meta.gaps[gk];
        tip.innerHTML = `<b style="color:#ffd23f">${gp.label}</b><div class="m">${typeName(gp.pre)} → ${typeName(gp.post)} · ${SIDE_RU[SIDE[gp.pre]]} · surfaces ${gp.gap_um} µm apart. Electrical synapses are invisible in the EM connectome; this one is added from experiments.</div>`;
        tip.hidden = false; tip.style.left = Math.min(mouse[0] + 14, innerWidth - 270) + "px"; tip.style.top = (mouse[1] + 14) + "px"; }
      else if (i < 0) tip.hidden = true;""")
rep('<label class="check"><input type="checkbox" id="neuropil" checked>',
    '<label class="check"><input type="checkbox" id="gapsOn" checked> <span style="color:#ffd23f">◆</span> Electrical synapses of the escape circuit (yellow). Neuron flashes = chemical transmission</label>\n  <label class="check"><input type="checkbox" id="neuropil" checked>')
rep('$("neuropil").onchange = e => neuropil.visible = e.target.checked;',
    '$("neuropil").onchange = e => neuropil.visible = e.target.checked;\n$("gapsOn").onchange = e => { gapGroup.visible = e.target.checked; worker.postMessage({ type: "gapOn", on: e.target.checked }); };')

'''
k = s.index('assert "meta.gf"')
s = s[:k] + block + s[k:]
p.write_text(s, encoding="utf-8")
print("patched")
