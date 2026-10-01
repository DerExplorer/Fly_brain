"""One-off edit of make_page.py: motor neurons without fatigue; readout baselines for the new spontaneous levels."""
from pathlib import Path
p = Path(__file__).parent / "make_page.py"
s = p.read_text(encoding="utf-8")
block = r"""# motor neurons sustain firing (no fatigue); readout baselines match the higher spontaneous activity (fix3.py)
rep("if (adapt) a[i] += inAL[i] ? dA : dAall;", "if (adapt) a[i] += inAL[i] ? dA : (noAd[i] ? 0 : dAall);")
rep("let spontP = 0, dAall = 0, thrS;", "let spontP = 0, dAall = 0, thrS, noAd;")
rep("    inAL = new Uint8Array(N); for (const i of m.al) inAL[i] = 1;", "    inAL = new Uint8Array(N); for (const i of m.al) inAL[i] = 1;\n    noAd = new Uint8Array(N); for (const i of m.noAdapt || []) noAd[i] = 1;")
rep("dAall: meta.dAall,", "dAall: meta.dAall, noAdapt: meta.noAdapt,")
rep("const READ_BASE = { rest: { wingmn: 8, legmn: 5 }, walk: { mn9: 30, wingmn: 20, legmn: 20, gf: 10 }, flight: { mn9: 30, wingmn: 20, legmn: 15, gf: 10 } };",
    "const READ_BASE = { rest: { mn9: 12, wingmn: 22, legmn: 40, gf: 8 }, walk: { mn9: 25, wingmn: 30, legmn: 50, gf: 10 }, flight: { wingmn: 30, legmn: 45, gf: 12 } };")

"""
k = s.index('assert "meta.gf"')
s = s[:k] + block + s[k:]
p.write_text(s, encoding="utf-8")
print("patched")
