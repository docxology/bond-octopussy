# Versioning and releases

New development uses calendar versions (`YYYY.MM.DD`, with an optional
numeric revision). The current development version is `2026.12.29`.
Use the exact commit when citing a development checkout.

Keep `pyproject.toml`, the package and mission provenance versions, the
local package entry in `uv.lock`, `CITATION.cff`, CodeMeta, Zenodo metadata,
the manuscript and the newest versioned heading in `CHANGELOG.md` in sync.
Keep the protocol dependency on its independent version and pinned revision.

The `0.1.0` citation and original manuscript date are 2026-08-04. The
[repository standard update](../releases/v0.1.0.md) on 2026-12-26 retained
that version. The citation keeps the original date with its historical
reference. The development entry carries no release date or DOI.

Before a release, regenerate the documentation, run the
[verification checks](../verification.md) and update `docs/releases/`.
Tags and archival deposits require maintainer authorization. Preserve
existing tags and minted DOIs.
