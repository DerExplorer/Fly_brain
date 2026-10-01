from pathlib import Path
p = Path("make_page.py"); s = p.read_text(encoding="utf-8")
a = s.index("# default view: straight from above")
b = s.index('$("reset").onclick = () => {""")', a) + len('$("reset").onclick = () => {""")\n')
block = s[a:b]
s = s[:a] + s[b:]
k = s.index('assert "meta.gf"')
s = s[:k] + block + "\n" + s[k:]
p.write_text(s, encoding="utf-8"); print("moved")
