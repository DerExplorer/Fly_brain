"""One-off edit of make_page.py: replace the 3 state buttons with a 5-step brain-state slider."""
from pathlib import Path

p = Path(__file__).parent / "make_page.py"
s = p.read_text(encoding="utf-8")
block = r'''# brain-state slider: reaction only < sleep < resting < walking < flight (states5.py)
rep("""    <div class="seg" id="states" role="group" aria-label="Fly state">
      <button type="button" id="state-flight" aria-pressed="false">Flying</button>
      <button type="button" id="state-sitting" aria-pressed="false">Sitting</button>
      <button type="button" id="state-quiet" aria-pressed="true">Reaction only</button>
    </div>""", """    <input type="range" id="stateRange" min="0" max="4" step="1" value="0" aria-label="Brain state" list="stateTicks">
    <div class="ticks" aria-hidden="true"><span>Reaction<br>only</span><span>Sleep</span><span>Resting</span><span>Walking</span><span>Flying</span></div>""")
rep(".statebox { display: grid; gap: 6px; }",
    ".statebox { display: grid; gap: 6px; }\n#stateRange { width: 100%; accent-color: var(--accent); margin: 2px 0 0; }\n"
    ".ticks { display: grid; grid-template-columns: repeat(5, 1fr); font-size: 11px; color: var(--muted); text-align: center; line-height: 1.2; }\n"
    ".ticks span:first-child { text-align: left; } .ticks span:last-child { text-align: right; }")
rep("""const STATE_NOTE = {
  flight: "Awake and aroused: spontaneous activity everywhere, plus optic flow, wind on the antennae, haltere and wing sensors.",
  sitting: "Awake: spontaneous activity everywhere, plus leg joint and load sensors (the fly is standing).",
  quiet: "No background input: the nervous system is silent until a stimulus arrives.",
};
let fstate = "quiet";""", """const STATE_KEYS = ["reaction", "sleep", "rest", "walk", "flight"];
const STATE_NOTE = {
  reaction: "Blank slate: no background at all, the nervous system stays silent until a stimulus arrives.",
  sleep: "Deep sleep: only rare spontaneous firing, and stimuli act weaker (sleeping flies react less).",
  rest: "Awake but still: spontaneous activity everywhere, plus leg load sensors (the fly is standing).",
  walk: "Walking: more spontaneous activity, leg joint sensors busy, the world slowly streams past the eyes.",
  flight: "Flying, the most aroused state: the whole visual field streams past, plus wind on the antennae, haltere and wing sensors.",
};
let fstate = "reaction";""")
rep('  fstate = k; setSeg(["state-flight", "state-sitting", "state-quiet"], "state-" + k); $("stateNote").textContent = STATE_NOTE[k];',
    '  fstate = k; $("stateRange").value = STATE_KEYS.indexOf(k); $("stateNote").textContent = STATE_NOTE[k];')
rep('["flight", "sitting", "quiet"].forEach(k => $("state-" + k).onclick = () => applyState(k));\n$("stateNote").textContent = STATE_NOTE.quiet;',
    '$("stateRange").oninput = e => applyState(STATE_KEYS[+e.target.value]);\n$("stateNote").textContent = STATE_NOTE.reaction;')
# sleep: stimuli act weaker
rep("  worker.postMessage({ type: \"stim\", key, on: true, idx, rate: base * gainMul, rates: meta.senses[key]?.rates, mult: gainMul, ms: holdMode ? 0 : 100 });",
    "  const g = gainMul * (meta.stateGain?.[fstate] ?? 1);\n"
    "  worker.postMessage({ type: \"stim\", key, on: true, idx, rate: base * g, rates: meta.senses[key]?.rates, mult: g, ms: holdMode ? 0 : 100 });")

'''
k = s.index('assert "meta.gf"')
s = s[:k] + block + s[k:]
p.write_text(s, encoding="utf-8")
print("patched")

# readouts: compare with the usual level of each state, so walking/flight background does not light "swallowing"/"wings"
p = Path(__file__).parent / "make_page.py"
s = p.read_text(encoding="utf-8")
block2 = r'''rep("on = roN[k] >= r.th; }", "on = roN[k] >= r.th + (READ_BASE[fstate]?.[r.key] || 0); }")
rep("on = hz(roL[k]) + hz(roR[k]) > r.th; }", "on = hz(roL[k]) + hz(roR[k]) > r.th + (READ_BASE[fstate]?.[r.key] || 0); }")
rep("const READOUTS = [", """// usual background level per state (states5.py), added to each readout's threshold
const READ_BASE = { rest: { wingmn: 8, legmn: 5 }, walk: { mn9: 30, wingmn: 20, legmn: 20, gf: 10 }, flight: { mn9: 30, wingmn: 20, legmn: 15, gf: 10 } };
const READOUTS = [""")

'''
k = s.index('assert "meta.gf"')
s = s[:k] + block2 + s[k:]
p.write_text(s, encoding="utf-8")
print("patched readouts")
