"""Re-apply template.html to an already built page without re-running the simulation."""
from pathlib import Path
here = Path(__file__).parent
out = here / "fly_brain_3d.html"
html = out.read_text(encoding="utf-8")
a = html.index("const DATA = ") + len("const DATA = ")
b = html.index(";\n", a)
data = html[a:b]
tpl = (here / "template.html").read_text(encoding="utf-8")
out.write_text(tpl.replace("/*__DATA__*/null", data), encoding="utf-8")
print("ok", len(data))
