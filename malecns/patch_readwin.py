"""One-off edit of make_page.py: readouts average over 100 ms (one stray spike no longer reads as 50 Hz); region counts stay 20 ms."""
from pathlib import Path

p = Path(__file__).parent / "make_page.py"
s = p.read_text(encoding="utf-8")
block = r'''# readouts over 100 ms, region counts over the last 20 ms
rep("const WIN = 200;             // steps = 20 ms", "const WIN = 1000;            // steps = 100 ms (readouts); region counts use the last 20 ms\nconst mark20 = new Uint32Array(N);")
rep("""  for (const r of recent) for (const i of r.spikes) {
    const first = mark[i] !== markGen;
    if (first) { mark[i] = markGen; counts[GROUP[i]]++; }""", """  for (const r of recent) { const last20 = r.step >= simStep - 200; for (const i of r.spikes) {
    const first = mark[i] !== markGen;
    if (first) mark[i] = markGen;
    if (last20 && mark20[i] !== markGen) { mark20[i] = markGen; counts[GROUP[i]]++; }""")
rep("    if (ks) for (const k of ks) { SIDE[i] === 1 ? roL[k]++ : roR[k]++; if (first) roN[k]++; }\n  }",
    "    if (ks) for (const k of ks) { SIDE[i] === 1 ? roL[k]++ : roR[k]++; if (first) roN[k]++; }\n  } }")

'''
k = s.index('assert "meta.gf"')
s = s[:k] + block + s[k:]
p.write_text(s, encoding="utf-8")
print("patched")
