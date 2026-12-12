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

Render the hydrated sections to a PDF with Pandoc and XeLaTeX:

```bash
cd docs/manuscript
pandoc --standalone --fail-if-warnings --pdf-engine=xelatex \
  --metadata-file=config.yaml \
  --citeproc --bibliography=references.bib \
  [0-9][0-9]_*.md -o working-draft.pdf
```

Prerequisites: Pandoc with `--citeproc`, a XeLaTeX installation, plus
`config.yaml` and `references.bib` in this directory. Output:
`docs/manuscript/working-draft.pdf`.

## Generated output and fixture roles

`output/manuscript/` is the generated render target: the token-hydrated copies
written by that script. It is git-ignored, regenerable output and never a
source copy — edit the sections here, not there. This repository carries no
`_template_resources/` or other fixture manuscript tree.
