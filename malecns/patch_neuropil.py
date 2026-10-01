"""One-off edit of make_page.py: faint neuropil layer drawn from a synapse sample (+ its own checkbox)."""
from pathlib import Path

p = Path(__file__).parent / "make_page.py"
s = p.read_text(encoding="utf-8")
block = r'''# tissue shape: 270,000 sampled synapses fill the neuropil (neuromere bulges, oesophageal foramen, nerve roots)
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

'''
k = s.index('assert "meta.gf"')
s = s[:k] + block + s[k:]
p.write_text(s, encoding="utf-8")
print("patched")
