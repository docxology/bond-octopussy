"""Render the hydrated manuscript with Pandoc.

Assembles a self-contained render directory under ``output/manuscript/``:
copies ``config.yaml`` and ``references.bib`` beside the token-resolved
sections and the generated figures under ``figures/``, then invokes Pandoc with
``--fail-if-warnings``. Run ``scripts/z_generate_manuscript_variables.py``
first to hydrate the sections and render the figures.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MANUSCRIPT_SOURCE = PROJECT_ROOT / "docs" / "manuscript"
FIGURE_SOURCE = PROJECT_ROOT / "output" / "figures"
RENDER_DIR = PROJECT_ROOT / "output" / "manuscript"


def _prepare_render_dir() -> list[str]:
    shutil.copy(MANUSCRIPT_SOURCE / "config.yaml", RENDER_DIR / "config.yaml")
    shutil.copy(MANUSCRIPT_SOURCE / "references.bib", RENDER_DIR / "references.bib")
    figure_target = RENDER_DIR / "figures"
    figure_target.mkdir(parents=True, exist_ok=True)
    for figure in sorted(FIGURE_SOURCE.glob("*.png")):
        shutil.copy(figure, figure_target / figure.name)
    return [path.name for path in sorted(RENDER_DIR.glob("[0-9][0-9]_*.md"))]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--format", choices=("html", "pdf"), default="html")
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args(argv)

    if not RENDER_DIR.is_dir() or not any(RENDER_DIR.glob("[0-9][0-9]_*.md")):
        print("no hydrated manuscript; run scripts/z_generate_manuscript_variables.py first", file=sys.stderr)
        return 1
    if shutil.which("pandoc") is None:
        print("pandoc is required to render the manuscript", file=sys.stderr)
        return 1

    sections = _prepare_render_dir()
    target = args.output if args.output is not None else RENDER_DIR / f"working-draft.{args.format}"
    command = [
        "pandoc",
        "--standalone",
        "--fail-if-warnings",
        f"--to={args.format}",
        "--metadata-file=config.yaml",
        "--citeproc",
        "--bibliography=references.bib",
        *sections,
        "-o",
        str(target),
    ]
    if args.format == "pdf":
        command.extend(["--pdf-engine=xelatex"])
    result = subprocess.run(command, cwd=RENDER_DIR, check=False)
    if result.returncode == 0:
        print(f"rendered {target}")
    return int(result.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
