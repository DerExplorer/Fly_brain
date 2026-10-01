# Fly Brain — live connectome simulations in the browser

Two interactive 3D pages that simulate a whole fruit-fly nervous system, neuron by neuron, right in the browser,
using the leaky integrate-and-fire model of [Shiu et al. 2024 (Nature)](https://www.nature.com/articles/s41586-024-07763-9)
on real electron-microscopy connectomes.

| Page | Connectome | Folder |
|---|---|---|
| **Live Male Fly CNS** — brain + ventral nerve cord, ~165,000 neurons, 6.2 M connections | [MaleCNS v1.0](https://male-cns.janelia.org/) (Janelia / Cambridge / Google) | `malecns/live/` |
| **Live Fly Brain** — female brain, ~139,000 neurons | [FlyWire v783](https://flywire.ai/) | `live/` |

**Online:** https://derexplorer.github.io/Fly_brain/ (GitHub Pages, once enabled)

## What the male page does

- **Senses**: sugar, bitter, food odor (vinegar), CO₂, looming shadow, head touch, sound, heat, courtship drive (P1),
  vision (flicker, moving object), female nearby (sight + foreleg pheromone taste).
- **Brain-state slider**: reaction only → sleep → resting → walking → flying. States set spontaneous activity, sensory
  background and how strongly the fly reacts (sleep: weaker; flight: vision ~2× more sensitive, no jumping/swallowing/song).
- **Readouts**: escape command (giant fibre DNp01), jump motor neuron TTMn, swallowing MN9, song command pIP10, wing and leg motor neurons.
- **Electrical synapses** of the escape circuit (GF → TTMn, GF → PSI), which the EM connectome cannot see, added from
  experiments and drawn as yellow markers.
- **Tissue shape** from a 270,000-synapse sample; anatomical front view (back up, no mirroring), nerve cord on/off.

## Run locally

The pages load their data with `fetch`, so they need a small web server (double-clicking the HTML will not work):

```
python -m http.server 8765
```

then open http://localhost:8765/malecns/live/index.html (male CNS) or http://localhost:8765/live/index.html (female brain).
On Windows, `Open Live Male Fly CNS.bat` / `Open Live Fly Brain.bat` do this in one click.

## Rebuild the data

Requires [uv](https://docs.astral.sh/uv/) and a sibling clone of [flypoke](https://github.com/vshapenko/flypoke)
(`../flypoke`, used for the network loader and the reference simulator).

- Male: `malecns/build_male.py` downloads the MaleCNS tables (~1.1 GB), skeletons and neuron meshes, calibrates the model
  and writes `malecns/live/*.b64.txt` + `meta.json`; `malecns/make_page.py` builds the page from `live/page.html`.
- Female: `build_live.py` (FlyWire data via flypoke).

Calibration notes live next to the code (`calibrate.py`, `realistic.py`, `stability.py`, `states5.py`, `state_react.py`,
`fix3.py`, `gap_test.py`).

## Model notes and limits

The simulation is a hypothesis generator, not a quantitative brain. Additions on top of Shiu et al.: synaptic weight
calibrated to MaleCNS synapse counts, spike-frequency adaptation, realistic transmitter rules (unknown transmitters silent,
antennal-lobe local neurons inhibitory), state-dependent thresholds, symmetry repair of the right MN9, four electrical
synapses. Not modelled: neuromodulators, learning/plasticity, neuron morphology (point neurons), graded-potential neurons, the body.

## Data and licences

- MaleCNS v1.0 connectome: CC-BY, © HHMI Janelia FlyEM and collaborators.
- FlyWire v783 connectome and annotations (Dorkenwald et al. 2024; Schlegel et al. 2024): CC-BY.
- Model: Shiu et al. 2024, *A Drosophila computational brain model reveals sensorimotor processing*, Nature 634:210–219.
- three.js (MIT) is loaded from jsDelivr.
