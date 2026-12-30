# Manuscript · Octopussy: FABERGÉ

Forensics, logistics, and device-sweep manuscript for the FABERGÉ film
package. The numbered `NN_*.md` sections are templates whose `{{TOKEN}}`s are
resolved by `scripts/z_generate_manuscript_variables.py` into
`output/manuscript/`; the live source of truth for tokens is
`src/octopussy/manuscript_variables.py`.

## Sections

| File | Contents |
|---|---|
| [`00_abstract.md`](00_abstract.md) | Abstract |
| [`01_introduction.md`](01_introduction.md) | Introduction |
| [`02_methodology.md`](02_methodology.md) | Methodology |
| [`03_results.md`](03_results.md) | Results |
| [`04_conclusion.md`](04_conclusion.md) | Conclusion |
| [`05_experimental_setup.md`](05_experimental_setup.md) | Experimental setup |
| [`06_reproducibility.md`](06_reproducibility.md) | Reproducibility |
| [`07_scope_and_related_work.md`](07_scope_and_related_work.md) | Scope and related work |
| [`99_references.md`](99_references.md) | References |

Sidecars:

- `config.yaml` — paper metadata, keywords, render/testing toggles.
- `config.yaml.example` — reference copy of every configurable field.
- `references.bib` — BibTeX bibliography.
- `SYNTAX.md` — citation/figure/token syntax reference.

Regenerate the resolved manuscript and figures with:

```bash
uv run python scripts/z_generate_manuscript_variables.py
```

## Render

Regenerate first, then render the hydrated sections from `output/manuscript/`.
The render script copies `config.yaml`, `references.bib`, and the generated
figures into the render directory before invoking Pandoc:

```bash
uv run python scripts/z_generate_manuscript_variables.py
uv run python scripts/render_manuscript.py                 # HTML
uv run python scripts/render_manuscript.py --format pdf    # PDF (XeLaTeX)
```

Prerequisites: Pandoc (with `--citeproc`) for HTML, plus a XeLaTeX
installation for PDF. Output: `output/manuscript/working-draft.html` or
`output/manuscript/working-draft.pdf`.

## Generated output and fixture roles

`output/manuscript/` is the generated render target: the token-hydrated copies
written by that script. It is git-ignored, regenerable output and never a
source copy — edit the sections here, not there. This repository carries no
`_template_resources/` or other fixture manuscript tree.

## Public-repository standard snapshot

The numbered `{{TOKEN}}` sources above remain the canonical authoring inputs
for the repository's hydration pipeline (`scripts/z_generate_manuscript_variables.py`).
The resolved snapshot under `resolved/` is what `docs/manuscript/config.yaml`
lists for the docxology public-repository standard validator and renderer, so
the manuscript can be validated without unresolved template tokens.

Refresh the snapshot from the repository root on the recorded interpreter
version. Inspect the diff before committing. The setup section records
the Python patch version.

```sh
uv sync --locked --extra dev
uv run --no-sync python scripts/z_generate_manuscript_variables.py
target=docs/manuscript
mkdir -p "$target/resolved/figures"
cp output/manuscript/[0-9][0-9]_*.md "$target/resolved/"
for image in forgery_fingerprints rail_network sweep_heatmap varnish_scatter
do
    cp "output/figures/$image.png" "$target/figures/"
    cp "output/figures/$image.png" "$target/resolved/figures/"
done
uv run --no-sync python scripts/standard_render_manuscript.py --root . --validate-only
```
