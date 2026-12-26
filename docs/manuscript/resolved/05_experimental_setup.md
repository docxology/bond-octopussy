# Experimental setup

All experiments are configured through `docs/manuscript/config.yaml` and the module
constants in `src/octopussy/`. The pipeline is deterministic: every random
draw comes from `numpy.random.default_rng(seed)` with seed 7.

## Scenario constants

| Pipeline | Configuration |
|---|---|
| Forgery detection | 14-pigment library over 24 UV-VIS bands (320–760 nm) |
| Forgery detection | Exhibit of 4 artifacts screened end-to-end |
| Varnish ageing | Exhibit surfaces *tsar_egg* (claimed 1910) and *forged_dupe*, dated on the same band grid |
| Varnish ageing | Authored true ages 116 y and 3 y; ±15 y consistency tolerance; 32 noise realizations per scatter |
| Cover logistics | 9 directed rail segments across 8 stations |
| Cover logistics | 3 payload units, 400-minute deadline |
| Rolling stock | 7 scheduled circus trips |
| Concealment sweep | 100 detectors on a 10×10 lattice |
| Concealment sweep | 4 cargo containers against 6 density profiles |

Every value in this table is injected from the live package surface rather
than transcribed, so changing a scenario constant in `src/` changes this table
on the next render.

## Environment

Environment used for this report: Python 3.15.2. No generation
timestamp is recorded: a wall-clock stamp used to be injected here and written
into `output/data/manuscript_variables.json`, which made two regenerations
differ and falsified the byte-identity claim in the reproducibility section.
Determinism was judged the more useful property, and mission provenance already
carries an `input_hash`. Versions of the scientific stack (numpy, matplotlib)
are pinned through the package's `pyproject.toml`; the frozen protocol
dependency `bond-api` is resolved as a local path source.

The full run is driven by `scripts/mission_execute.py` (mission outcome and
figures) and `scripts/z_generate_manuscript_variables.py` (token hydration and
the resolved manuscript tree). Neither requires network access.
