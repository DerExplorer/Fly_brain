"""One-off edit of make_page.py: stimulus-strength slider only in 'Reaction only'; elsewhere the state sets it."""
from pathlib import Path
p = Path(__file__).parent / "make_page.py"
s = p.read_text(encoding="utf-8")
block = r"""# stimulus strength: the user's slider in "Reaction only", set by the brain state everywhere else
rep('  <div class="row"><label for="gain">Stimulus strength</label>', '  <div class="row" id="gainRow"><label for="gain">Stimulus strength</label>')
rep('  const g = gainMul * (sg[key] ?? sg["*"] ?? 1);', '  const g = (fstate === "reaction" ? gainMul : 1) * (sg[key] ?? sg["*"] ?? 1);')
rep('  fstate = k; $("stateRange").value = STATE_KEYS.indexOf(k);', '  $("gainRow").hidden = k !== "reaction";\n  fstate = k; $("stateRange").value = STATE_KEYS.indexOf(k);')
rep('  sleep: "Deep sleep: only rare spontaneous firing, and stimuli act weaker (sleeping flies react less).",',
    '  sleep: "Deep sleep: rare spontaneous firing; every neuron is harder to excite and stimuli arrive weaker, so reactions are faint and no song starts.",')
rep('  rest: "Awake but still: spontaneous activity everywhere, plus leg load sensors (the fly is standing).",',
    '  rest: "Awake but still: spontaneous activity everywhere, leg load sensors on. Normal reactions: jump from a shadow, swallow sugar, sing to a female.",')
rep('  walk: "Walking: more spontaneous activity, leg joint sensors busy, the world slowly streams past the eyes.",',
    '  walk: "Walking: more spontaneous activity, leg sensors busy, the world slowly streams past. Vision is more sensitive; courtship and feeding still possible.",')
rep('  flight: "Flying, the most aroused state: the whole visual field streams past, plus wind on the antennae, haltere and wing sensors.",',
    '  flight: "Flying, the most aroused state: the whole visual field streams past and vision is about twice as sensitive. No jumping (legs tucked), no swallowing, no song (wings busy).",')
rep('  reaction: "Blank slate: no background at all, the nervous system stays silent until a stimulus arrives.",',
    '  reaction: "Blank slate: no background at all, the nervous system stays silent until a stimulus arrives. Set the stimulus strength yourself.",')

"""
k = s.index('assert "meta.gf"')
s = s[:k] + block + s[k:]
p.write_text(s, encoding="utf-8")
print("patched")
