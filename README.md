# Fly Brain

Live simulation of a whole fruit-fly nervous system in the browser. Every neuron is a leaky integrate-and-fire unit
([Shiu et al. 2024](https://www.nature.com/articles/s41586-024-07763-9)), wired by real electron-microscopy connectomes.

**Demo:** https://derexplorer.github.io/Fly_brain/ (loads about 50 MB, best on a desktop)

| Page | Connectome | Neurons |
|---|---|---|
| [Male CNS](https://derexplorer.github.io/Fly_brain/malecns/live/index.html): brain and nerve cord | [MaleCNS v1.0](https://male-cns.janelia.org/) | ~165,000 |
| [Female brain](https://derexplorer.github.io/Fly_brain/live/index.html) | [FlyWire v783](https://flywire.ai/) | ~139,000 |
| [Taste recording](https://derexplorer.github.io/Fly_brain/fly_brain_3d.html): sugar and bitter, precomputed | FlyWire v783 | 139,000 simulated |

Pick a sense (sugar, vinegar, looming shadow, sound, female nearby...) and watch the signal travel to the motor neurons.
On the male page a slider sets the brain state: reaction only, sleep, resting, walking, flying. Click a neuron to see
its type, stimulate it or silence it.

## Run locally

```
python -m http.server 8765
```

Then open http://localhost:8765/. On Windows the two `.bat` files do the same.

## Rebuild the data

Needs [uv](https://docs.astral.sh/uv/) and [flypoke](https://github.com/vshapenko/flypoke) cloned next to this folder.
The exact commands are at the top of the scripts.

- Male: `malecns/download.py` (1.1 GB), `malecns/synapse_cloud.py`, `malecns/build_male.py`
- Female: `build_live.py`
- Taste recording: `build_viz.py`

`malecns/calibrate.py` compares synapse counts of the two datasets, `malecns/validate.py` prints the responses in every brain state.

## Differences from the original model

- synaptic weight scaled down for MaleCNS, which reports more synapses per connection
- spike-frequency adaptation
- neurons with an unknown transmitter are silent, antennal-lobe local neurons inhibit (can be switched off)
- brain states: spontaneous firing, sensory background and shifted thresholds
- giant-fibre electrical synapses, which are not visible in EM, added from the literature
- the partly traced right MN9 gets the inputs of the left one

There are no neuromodulators, plasticity, neuron morphology or body, so treat it as a toy for exploring the wiring,
not as a quantitative model.

## Data

- MaleCNS v1.0 (HHMI Janelia FlyEM and collaborators): CC BY
- FlyWire v783 (Dorkenwald et al. 2024, Schlegel et al. 2024): the [connectivity tables](https://zenodo.org/records/10676866) are CC BY 4.0,
  other FlyWire public release data, such as the neuron meshes, is [CC BY-NC 4.0](https://join.flywire.ai/guidelines)

## License

The code is under the [MIT License](LICENSE). The data files in `live/`, `malecns/live/` and `fly_brain_3d.html` are derived
from the datasets above and keep their licenses.
