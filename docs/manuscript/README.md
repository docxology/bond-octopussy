# Manuscript · Octopussy: FABERGÉ

Forensics, logistics, and device-sweep manuscript for the FABERGÉ film
package. The numbered `NN_*.md` sections are templates whose `{{TOKEN}}`s are
resolved by `scripts/z_generate_manuscript_variables.py` into
`output/manuscript/`; the live source of truth for tokens is
`src/octopussy/manuscript_variables.py`.

## Sections

| File | Contents |
|---|---|
| `00_abstract.md` | Abstract |
| `01_introduction.md` | Introduction |
| `02_methodology.md` | Methodology |
| `03_results.md` | Results |
| `04_conclusion.md` | Conclusion |
| `05_experimental_setup.md` | Experimental setup |
| `06_reproducibility.md` | Reproducibility |
| `07_scope_and_related_work.md` | Scope and related work |
| `99_references.md` | References |

Sidecars:

- `config.yaml` — paper metadata, keywords, render/testing toggles.
- `config.yaml.example` — reference copy of every configurable field.
- `references.bib` — BibTeX bibliography.
- `SYNTAX.md` — citation/figure/token syntax reference.

Regenerate the resolved manuscript and figures with:

```bash
uv run python scripts/z_generate_manuscript_variables.py
```

## Generated output and fixture roles

`output/manuscript/` is the generated render target: the token-hydrated copies
written by that script. It is git-ignored, regenerable output and never a
source copy — edit the sections here, not there. This repository carries no
`_template_resources/` or other fixture manuscript tree.
