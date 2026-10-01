"""One-off edit of make_page.py: state-dependent reactions (threshold shifts, motor gating, per-sense gains)."""
from pathlib import Path

p = Path(__file__).parent / "make_page.py"
s = p.read_text(encoding="utf-8")
block = r'''# state-dependent reactions (state_react.py): per-neuron threshold shift + per-sense stimulus gain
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

'''
k = s.index('assert "meta.gf"')
s = s[:k] + block + s[k:]
p.write_text(s, encoding="utf-8")
print("patched")
