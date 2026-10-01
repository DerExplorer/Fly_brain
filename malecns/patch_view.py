"""One-off edit of make_page.py: anatomical top view (fly lying on a table) and a nerve-cord on/off switch."""
from pathlib import Path

p = Path(__file__).parent / "make_page.py"
s = p.read_text(encoding="utf-8")

# 1) positions now come in an anatomical frame from build_male.py: drop the in-page rotation
a = s.index("# lay the CNS horizontally: brain on the left, nerve cord to the right")
end = 'MV[i + 1] = x; }""")\n'
b = s.index(end, a) + len(end)
s = s[:a] + s[b:]

# 2) camera: z is "up" (the fly's back), look from the front-above at the fly lying on the x-y plane
a = s.index("# the male CNS is tall: frame it a little further out")
b = s.index('assert "meta.gf"')
s = s[:a] + r'''# camera: the fly lies belly-down on the x-y plane (z = its back); look at it from above and slightly in front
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
  const d = Math.max((box[1] - box[0]) / 2 / (t * asp), (box[3] - box[2]) / 2 / t) * 1.35;
  controls.target.copy(C0);
  camera.position.set(C0.x, C0.y - d * 0.62, C0.z + d * 0.8);
  controls.update();
}""")
rep('addEventListener("resize", resize); resize();', 'addEventListener("resize", resize); resize();\nframe();\nwindow.flyView = { camera, controls, C0, scene, points, halo, shapes, uniforms, renderer };')

# 3) nerve-cord switch: hide it behind the neck and take it out of the simulation
rep('<label class="check"><input type="checkbox" id="strict">',
    '<label class="check"><input type="checkbox" id="vnc" checked> Include the nerve cord (the body part behind the neck)</label>\n  <label class="check"><input type="checkbox" id="strict">')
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

''' + s[b:]
s = s.replace('assert "meta.gf" not in s and "meta.skel" not in s', 'assert "meta.gf" not in s and "meta.skel" not in s and "flyView = { camera, controls, C0, box" not in s')
p.write_text(s, encoding="utf-8")
print("patched")
