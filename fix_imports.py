"""Load three.js without an import map (the artifact host may inject module scripts first),
and surface any load/runtime error on the loading screen."""
from pathlib import Path

p = Path(__file__).parent / "live" / "page.html"
s = p.read_text(encoding="utf-8")
old_map = s[s.index('<script type="importmap">'):s.index("</script>", s.index('<script type="importmap">')) + len("</script>\n")]
s = s.replace(old_map, "")
err = '''<script>
// show any failure on the loading screen instead of hanging silently
function flyFail(msg) { const t = document.getElementById("loadtxt"); if (t && document.getElementById("loader")) t.textContent = "Error: " + msg; }
addEventListener("error", e => flyFail(e.message || (e.target && e.target.src ? "could not load " + e.target.src : "unknown error")), true);
addEventListener("unhandledrejection", e => flyFail(e.reason && e.reason.message ? e.reason.message : String(e.reason)));
</script>
'''
s = s.replace('<script type="module">', err + '<script type="module">', 1)
s = s.replace('import * as THREE from "three";',
              'import * as THREE from "https://cdn.jsdelivr.net/npm/three@0.160.0/+esm";', 1)
s = s.replace('import { OrbitControls } from "three/addons/controls/OrbitControls.js";',
              'import { OrbitControls } from "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/controls/OrbitControls.js/+esm";', 1)
assert "importmap" not in s and 'from "three"' not in s
p.write_text(s, encoding="utf-8")
print("ok")
