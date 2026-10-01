"""One-off edit of make_page.py: brighten the sparser nerve cord so its shape reads as clearly as the brain."""
from pathlib import Path

p = Path(__file__).parent / "make_page.py"
s = p.read_text(encoding="utf-8")
block = r'''# the nerve cord has 4-6x fewer points per volume than the brain: draw its resting dots and tissue brighter
rep("uClipX: { value: 1e9 },", "uClipX: { value: 1e9 }, uNeck: { value: meta.neckX },")
rep("uniform float uScale, uMode, uClipX; uniform vec3 uColors[10]; uniform vec3 uHop[6];",
    "uniform float uScale, uMode, uClipX, uNeck; uniform vec3 uColors[10]; uniform vec3 uHop[6];")
rep("      if (position.x > uClipX) { gl_PointSize = 0.0; vA = 0.0; }\n    }",
    "      if (uMode < 0.5 && position.x > uNeck && act < 0.5) vA *= 2.2;\n      if (position.x > uClipX) { gl_PointSize = 0.0; vA = 0.0; }\n    }")
rep("    uniform float uScale, uClipX;\n    varying float vA;", "    uniform float uScale, uClipX, uNeck;\n    varying float vA;")
rep("      vA = position.x > uClipX ? 0.0 : 1.0;", "      vA = position.x > uClipX ? 0.0 : (position.x > uNeck ? 3.0 : 1.0);")

'''
k = s.index('assert "meta.gf"')
s = s[:k] + block + s[k:]
p.write_text(s, encoding="utf-8")
print("patched")
