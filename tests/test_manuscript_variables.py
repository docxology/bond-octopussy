"""Tests for :mod:`octopussy.manuscript_variables` (+ the live token gate)."""

from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path

import pytest

from octopussy import manuscript_variables as mv

ROOT = Path(__file__).resolve().parents[1]
TOKEN_RE = re.compile(r"\{\{([A-Z0-9_]+)\}\}")


def test_load_config_missing_file():
    with pytest.raises(FileNotFoundError):
        mv.load_manuscript_config("/nonexistent/config.yaml")


def test_load_config_non_mapping(tmp_path):
    bad = tmp_path / "config.yaml"
    bad.write_text("- just\n- a\n- list\n", encoding="utf-8")
    with pytest.raises(ValueError):
        mv.load_manuscript_config(bad)


def test_generate_variables_shape():
    variables = mv.generate_variables()
    assert variables["FABERGE_IDENTITY"] == "Octopussy"
    assert variables["FABERGE_CODENAME"] == "FABERGÉ"
    assert variables["FABERGE_SEED"] == "7"
    assert variables["FABERGE_FLAGGED_FORGERY"].isdigit()
    assert variables["FABERGE_LOGISTICS_TRAINS"].isdigit()


def test_no_wall_clock_token_is_emitted():
    """The reproducibility section claims no wall-clock lands in an artifact.

    It used to be false: a GENERATION_TIMESTAMP token was emitted into
    output/data/manuscript_variables.json and printed as prose in the
    experimental-setup section, so two runs seconds apart differed. Bind the
    claim to the emitted set rather than to one token name — any value that
    parses as a datetime would reintroduce the defect.
    """
    iso_datetime = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}")
    variables = mv.generate_variables()
    assert "GENERATION_TIMESTAMP" not in variables
    stamped = {name: value for name, value in variables.items() if iso_datetime.search(value)}
    assert stamped == {}, f"wall-clock value(s) emitted into the manuscript variables: {stamped}"
    # Positive control: the detector does fire on a real timestamp.
    assert iso_datetime.search(datetime.now(timezone.utc).isoformat(timespec="seconds"))


def test_regeneration_is_byte_identical(tmp_path):
    """Prove the 'regenerating leaves a byte-identical tree' claim.

    Runs the full generation twice into separate trees — manuscript variables,
    the resolved manuscript sections, and every rendered figure — and compares
    the bytes. This is the assertion the reproducibility section names; before
    the timestamp was removed it failed on the variables JSON.
    """
    import json

    from octopussy.figures import generate_all

    digests = []
    for run in ("first", "second"):
        root = tmp_path / run
        variables = mv.generate_variables()
        (root / "data").mkdir(parents=True)
        (root / "data" / "manuscript_variables.json").write_text(
            json.dumps(variables, sort_keys=True, indent=2), encoding="utf-8"
        )
        mv.resolve_manuscript_tree(variables, output_dir=root / "manuscript")
        generate_all(root / "figures")
        digests.append(
            {
                str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in sorted(root.rglob("*"))
                if path.is_file()
            }
        )
    assert digests[0], "the byte-identity check scanned zero files — it would be vacuous"
    assert digests[0] == digests[1]


def test_generate_variables_uses_config_path(tmp_path):
    import shutil

    shutil.copy(ROOT / "docs" / "manuscript" / "config.yaml", tmp_path / "config.yaml")
    variables = mv.generate_variables(config_path=tmp_path / "config.yaml")
    assert variables["FABERGE_TITLE"].startswith("Octopussy")


def test_resolve_manuscript_tree_writes_files(tmp_path):
    variables = {"FABERGE_CODENAME": "FABERGÉ", "FABERGE_SEED": "7"}
    source = tmp_path / "ms"
    source.mkdir()
    (source / "00_intro.md").write_text("token {{FABERGE_CODENAME}} seed {{FABERGE_SEED}}\n", encoding="utf-8")
    (source / "03_results.md").write_text("{{FABERGE_CODENAME}}\n", encoding="utf-8")
    # A sidecar is ignored by the glob.
    (source / "SYNTAX.md").write_text("{{UNRESOLVED}}\n", encoding="utf-8")
    out_dir, resolved = mv.resolve_manuscript_tree(variables, manuscript_dir=source, output_dir=tmp_path / "out")
    assert resolved == ["00_intro.md", "03_results.md"]
    text = (tmp_path / "out" / "00_intro.md").read_text(encoding="utf-8")
    assert "FABERGÉ" in text and "{{" not in text


def test_resolve_manuscript_tree_strict_rejects_unresolved(tmp_path):
    variables = {}
    source = tmp_path / "ms"
    source.mkdir()
    (source / "00_intro.md").write_text("{{MISSING_TOKEN}}\n", encoding="utf-8")
    with pytest.raises(ValueError):
        mv.resolve_manuscript_tree(variables, manuscript_dir=source, output_dir=tmp_path / "out")


def test_live_token_cross_reference():
    """The index must link every section we check for generated tokens exactly once."""
    docs = ROOT / "docs"
    sections = sorted((docs / "manuscript").glob("[0-9][0-9]_*.md"))
    assert sections
    index = (docs / "documentation-index.md").read_text(encoding="utf-8")
    targets = re.findall(r"\]\((manuscript/[0-9]{2}_[^)/\s]+\.md)\)", index)
    assert sorted(targets) == [section.relative_to(docs).as_posix() for section in sections]

    variables = mv.generate_variables()
    for source in sections:
        text = source.read_text(encoding="utf-8")
        for token in TOKEN_RE.findall(text):
            assert token in variables, f"unresolved token {token} in {source.name}"


def test_detector_token_is_derived_from_the_mission_grid():
    """FABERGE_NUM_DETECTORS must track the real grid, not a frozen literal.

    Regression: the token was produced by a helper that returned a hardcoded
    100, so changing the mission lattice would have left the manuscript
    quoting a detector count the code no longer used.
    """
    from octopussy import mission

    variables = mv.generate_variables()
    assert int(variables["FABERGE_NUM_DETECTORS"]) == mission.SWEEP_GRID.nx * mission.SWEEP_GRID.ny
    assert int(variables["FABERGE_GRID_NX"]) == mission.SWEEP_GRID.nx
    assert int(variables["FABERGE_GRID_NY"]) == mission.SWEEP_GRID.ny
    assert int(variables["FABERGE_NUM_PIPELINES"]) == mission.PIPELINE_COUNT


def _modern_fraction(artifact, library) -> float:
    total = sum(w for _, w in artifact.mixture)
    modern = sum(w for p, w in artifact.mixture if library[p].introduced > artifact.claimed_year)
    return modern / total


def test_borderline_anachronism_picks_the_least_modern_fake():
    """The borderline case must be read off the exhibit, not asserted in prose."""
    from octopussy import forgery_detection as fg

    name, claimed, gap, modern = mv.borderline_anachronism()
    artifact = next(a for a in fg.DEFAULT_EXHIBIT if a.name == name)
    assert artifact.claimed_year == claimed

    fractions = {
        a.name: _modern_fraction(a, fg.PIGMENT_LIBRARY)
        for a in fg.DEFAULT_EXHIBIT
        if _modern_fraction(a, fg.PIGMENT_LIBRARY) > 0.0
    }
    assert modern == pytest.approx(min(fractions.values()))
    assert modern == pytest.approx(fractions[name])
    # The point of the case: it is a fake, but NOT the trivially-modern one.
    assert 0.0 < modern < 1.0, "the borderline case must not be an all-modern composition"
    assert gap == min(
        fg.PIGMENT_LIBRARY[p].introduced - claimed
        for p, _ in artifact.mixture
        if fg.PIGMENT_LIBRARY[p].introduced > claimed
    )


def test_borderline_case_is_actually_flagged_by_the_screen():
    """The results prose claims this artifact is still caught — prove it."""
    import numpy as np

    from octopussy import forgery_detection as fg

    name, _, _, _ = mv.borderline_anachronism()
    artifact = next(a for a in fg.DEFAULT_EXHIBIT if a.name == name)
    verdict = fg.screen_artifact(artifact, rng=np.random.default_rng(7))
    assert verdict.level in (fg.ForgeryLevel.LIKELY_FORGED, fg.ForgeryLevel.FORGED)


def test_borderline_anachronism_raises_when_exhibit_is_clean():
    """No anachronism anywhere must fail loudly, not return a silent default."""
    from octopussy import forgery_detection as fg

    honest = tuple(a for a in fg.DEFAULT_EXHIBIT if a.name == "tsar_egg")
    assert honest, "fixture precondition: an era-consistent artifact exists in the exhibit"
    assert _modern_fraction(honest[0], fg.PIGMENT_LIBRARY) == 0.0
    with pytest.raises(ValueError, match="no anachronistic pigment"):
        mv.borderline_anachronism(honest)


def test_generated_tokens_are_all_consumed_or_infrastructural():
    """Guard the reverse direction: a token nobody uses is dead weight."""
    variables = mv.generate_variables()
    used: set[str] = set()
    for source in sorted((ROOT / "docs" / "manuscript").glob("[0-9][0-9]_*.md")):
        used.update(TOKEN_RE.findall(source.read_text(encoding="utf-8")))
    unused = sorted(set(variables) - used)
    assert unused == [], f"tokens generated but never referenced by a section: {unused}"


BIB_KEY_RE = re.compile(r"^@\w+\{([^,]+),", re.MULTILINE)
CITE_RE = re.compile(r"@([A-Za-z][A-Za-z0-9_:.#$%&+?<>~/-]*\d{4}[A-Za-z0-9]*)")


def _section_text() -> str:
    return "\n".join(
        p.read_text(encoding="utf-8") for p in sorted((ROOT / "docs" / "manuscript").glob("[0-9][0-9]_*.md"))
    )


def test_bibliography_and_citations_agree():
    """Both directions: no dangling citation, no uncited entry.

    A one-way check would let an unused (and therefore unreviewed) reference
    sit in the bibliography forever, which is exactly how a fabricated source
    survives.
    """
    bib = (ROOT / "docs" / "manuscript" / "references.bib").read_text(encoding="utf-8")
    keys = set(BIB_KEY_RE.findall(bib))
    assert keys, "references.bib parsed to zero entries — the check would be vacuous"

    cited = set(CITE_RE.findall(_section_text()))
    assert cited, "no citations found in any numbered section — the check would be vacuous"

    assert cited - keys == set(), f"cited but missing from references.bib: {sorted(cited - keys)}"
    assert keys - cited == set(), f"in references.bib but never cited: {sorted(keys - cited)}"


def test_no_bare_metric_numerals_in_results_prose():
    """Results/abstract/conclusion prose must state metrics as tokens only.

    Strips code spans, resolved-token spans, figure syntax and section markup,
    then rejects any surviving standalone numeral. Catches the class of drift
    where a measured value is typed into prose and silently goes stale.
    """
    token_span = re.compile(r"\{\{[A-Z0-9_]+\}\}")
    for name in ("00_abstract.md", "03_results.md", "04_conclusion.md"):
        text = (ROOT / "docs" / "manuscript" / name).read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        text = re.sub(r"`[^`\n]*`", "", text)
        text = re.sub(r"!\[[^\]]*\]\([^)]*\)\{[^}]*\}", "", text, flags=re.DOTALL)
        text = token_span.sub("", text)
        stray = re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])", text)
        assert stray == [], f"hand-authored numeral(s) {stray} in {name}: use a manuscript token"


def test_worst_scoring_artifact_really_is_all_modern():
    """The prose calls the worst-scoring artifact 'the all-modern composition'.

    That adjective is not injected, so bind it: the artifact named by
    FABERGE_FORGERY_WORST must in fact be 100% post-claimed-year by weight.
    """
    from octopussy import forgery_detection as fg

    variables = mv.generate_variables()
    worst = next(a for a in fg.DEFAULT_EXHIBIT if a.name == variables["FABERGE_FORGERY_WORST"])
    assert _modern_fraction(worst, fg.PIGMENT_LIBRARY) == pytest.approx(1.0)


def test_station_count_token_matches_the_real_network():
    from octopussy import cover_logistics as cl

    variables = mv.generate_variables()
    assert int(variables["FABERGE_NUM_STATIONS"]) == len(cl.RailNetwork().nodes)
    assert int(variables["FABERGE_NUM_SEGMENTS"]) == cl.SEGMENT_COUNT


def test_borderline_anachronism_skips_zero_weight_mixture():
    """An artifact whose weights sum to zero has no meaningful fraction."""
    from octopussy import forgery_detection as fg

    weightless = fg.Artifact("weightless", 1900, (("titanium_white", 0.0),))
    with pytest.raises(ValueError, match="no anachronistic pigment"):
        mv.borderline_anachronism((weightless,))


def test_borderline_anachronism_keeps_the_best_when_a_worse_one_follows():
    """Scan order must not decide the answer."""
    from octopussy import forgery_detection as fg

    forward = mv.borderline_anachronism(fg.DEFAULT_EXHIBIT)
    reverse = mv.borderline_anachronism(tuple(reversed(fg.DEFAULT_EXHIBIT)))
    assert forward == reverse


def test_generate_variables_rejects_non_mapping_paper_section(tmp_path):
    config = tmp_path / "config.yaml"
    config.write_text("paper:\n  - not\n  - a mapping\n", encoding="utf-8")
    with pytest.raises(ValueError, match="'paper' section must be a mapping"):
        mv.generate_variables(config_path=config)


def test_validation_configs_match_live_pipelines_and_figures():
    """The declarative configs must not drift from the code surface."""
    import yaml

    from octopussy import mission
    from octopussy.figures import FIGURES

    contract = yaml.safe_load((ROOT / "docs" / "manuscript" / "layer_contract.yaml").read_text(encoding="utf-8"))
    domain_paths = {Path(p).name for p in contract["surfaces"]["domain_core"]["paths"]}
    assert domain_paths == {
        "forgery_detection.py",
        "varnish_ageing.py",
        "cover_logistics.py",
        "rolling_stock.py",
        "concealment_sweep.py",
        "source_locator.py",
    }

    profile = yaml.safe_load((ROOT / "domain_profile.yaml").read_text(encoding="utf-8"))
    paths = profile["artifact_expectations"]
    assert tuple(path for path in paths if path.endswith(".png")) == tuple(f"output/figures/{name}" for name in FIGURES)
    assert "output/data/mission_outcome.json" in paths
    assert "output/data/manuscript_variables.json" in paths

    scenario = yaml.safe_load((ROOT / "data" / "faberge_scenario.yaml").read_text(encoding="utf-8"))
    assert tuple(scenario["mission"]["pipelines"]) == mission.PIPELINES
    assert scenario["mission"]["seed"] == profile["benchmark_rubric"]["deterministic_seed"] == mission.SEED
    plan = yaml.safe_load((ROOT / "experiment_plan.yaml").read_text(encoding="utf-8"))
    assert plan["conditions"][0]["name"] == scenario["mission"]["codename"] == mission.CODENAME
    assert plan["metrics"]["primary"]["name"] == profile["benchmark_rubric"]["primary_metric"]
    assert tuple(plan["expected_figures"]) == tuple("fig:" + Path(name).stem.replace("_", "-") for name in FIGURES)
    for name in FIGURES:
        figure = ROOT / "docs" / "manuscript" / "figures" / name
        snapshot = ROOT / "docs" / "manuscript" / "resolved" / "figures" / name
        assert figure.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
        assert figure.read_bytes() == snapshot.read_bytes()


def test_package_and_report_versions_agree():
    """Detect stale distribution metadata or mission provenance after a version change."""
    from importlib.metadata import version

    from octopussy import __version__, mission
    from octopussy.manuscript_variables import generate_variables

    assert version("octopussy") == __version__ == mission.PACKAGE_VERSION == generate_variables()["FABERGE_VERSION"]
