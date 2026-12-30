"""Subprocess smoke tests for the thin mission-phase CLIs."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = PROJECT_ROOT / "scripts"


def _run(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )


def test_mission_brief_exit_zero():
    result = _run("mission_brief.py")
    assert result.returncode == 0
    assert "FABERGÉ" in result.stdout
    assert "octopussy" in result.stdout


def test_mission_recon_exit_zero():
    result = _run("mission_recon.py", "survey the hall")
    assert result.returncode == 0
    assert "survey the hall" in result.stdout


def test_mission_plan_exit_zero():
    result = _run("mission_plan.py")
    assert result.returncode == 0
    assert "forge_screen" in result.stdout and "concealed_sweep" in result.stdout


def test_mission_execute_writes_artifacts():
    result = _run("mission_execute.py")
    assert result.returncode == 0
    outcome_file = PROJECT_ROOT / "output" / "data" / "mission_outcome.json"
    assert outcome_file.is_file()
    payload = json.loads(outcome_file.read_text(encoding="utf-8"))
    assert payload["success"] is True
    assert set(payload["results"]) == {
        "forgery",
        "logistics",
        "concealment",
        "varnish",
        "rolling_stock",
        "source_locator",
    }
    assert payload["provenance"]["seed"] == 7
    assert (PROJECT_ROOT / "output" / "figures" / "forgery_fingerprints.png").is_file()


def test_mission_debrief_exit_zero():
    result = _run("mission_debrief.py")
    assert result.returncode == 0
    assert "lessons learned" in result.stdout


def test_demo_mission_runs_full_lifecycle():
    result = _run("demo_mission.py")
    assert result.returncode == 0
    assert "full mission lifecycle" in result.stdout
    assert "success: True" in result.stdout


def test_z_generate_writes_variables_and_manuscript(tmp_path):
    # Run against a fresh repo copy to avoid mutating tracked state.
    import shutil

    work = tmp_path / "pkg"
    shutil.copytree(PROJECT_ROOT, work, ignore=shutil.ignore_patterns(".git", ".venv", "output", "*.egg-info"))
    result = subprocess.run(
        [sys.executable, str(work / "scripts" / "z_generate_manuscript_variables.py")],
        cwd=work,
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert result.returncode == 0, result.stderr
    variables = json.loads((work / "output" / "data" / "manuscript_variables.json").read_text(encoding="utf-8"))
    assert variables["FABERGE_CODENAME"] == "FABERGÉ"
    resolved = (work / "output" / "manuscript" / "00_abstract.md").read_text(encoding="utf-8")
    assert "{{" not in resolved


def test_standard_render_manifest(tmp_path):
    result = _run("standard_render_manuscript.py", "--formats", "md", "--output-dir", str(tmp_path))
    assert result.returncode == 0, result.stderr
    manifest = json.loads((tmp_path / "render_manifest.json").read_text(encoding="utf-8"))
    combined = tmp_path / "_combined_manuscript.md"
    digest = hashlib.sha256(combined.read_bytes()).hexdigest()
    assert manifest["outputs"] == {combined.name: digest}
    assert manifest["formats"] == ["md"]
    assert manifest["skipped"] == []
    assert f"{combined.name}: {digest}" in result.stdout


def test_compliance_profile_and_failed_checks(tmp_path):
    (tmp_path / "compliance_profile.yaml").write_text(
        "required_files: [compliance_profile.yaml]\n"
        "required_directories: [tests]\n"
        "recommended_files: [extra.md]\n"
        "tests: {minimum_test_files: 2}\n",
        encoding="utf-8",
    )
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_only.py").touch()
    manuscript = tmp_path / "docs" / "manuscript"
    manuscript.mkdir(parents=True)
    (manuscript / "config.yaml").write_text("paper: 42\n", encoding="utf-8")
    result = _run("check_compliance.py", "--root", str(tmp_path), "--json")
    assert result.returncode == 1, result.stderr
    checks = {row["id"]: row["status"] for row in json.loads(result.stdout)["checks"]}
    assert checks["files.required.compliance_profile.yaml"] == "pass"
    assert checks["dirs.required.tests"] == "pass"
    assert checks["files.recommended.extra.md"] == "warn"
    assert checks["tests.suite"] == "fail"
    assert checks["versioning.pyproject"] == "fail"
    assert checks["manuscript.title"] == "fail"
    assert checks["manuscript.version"] == "fail"

    markdown = _run("check_compliance.py", "--root", str(tmp_path))
    assert markdown.returncode == 1, markdown.stderr
    assert "`tests.suite`" in markdown.stdout
    assert "`files.recommended.extra.md`" in markdown.stdout


@pytest.mark.parametrize("key", ["required_files", "tests"])
def test_compliance_rejects_invalid_profile_shape(tmp_path, key):
    from scripts._docxology_standard.compliance import audit_repo

    (tmp_path / "compliance_profile.yaml").write_text(f"{key}: 42\n", encoding="utf-8")
    with pytest.raises(TypeError, match=key):
        audit_repo(tmp_path)


def test_render_manuscript_recipe_produces_clean_html(tmp_path):
    """The documented render path must exit 0 and resolve tokens, refs, figures."""
    import shutil

    if shutil.which("pandoc") is None:
        pytest.skip("pandoc is not installed")

    work = tmp_path / "pkg"
    shutil.copytree(PROJECT_ROOT, work, ignore=shutil.ignore_patterns(".git", ".venv", "output", "*.egg-info"))
    generated = subprocess.run(
        [sys.executable, str(work / "scripts" / "z_generate_manuscript_variables.py")],
        cwd=work,
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert generated.returncode == 0, generated.stderr
    rendered = subprocess.run(
        [sys.executable, str(work / "scripts" / "render_manuscript.py")],
        cwd=work,
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert rendered.returncode == 0, rendered.stderr
    html = (work / "output" / "manuscript" / "working-draft.html").read_text(encoding="utf-8")
    assert "{{" not in html
    assert "@fig:" not in html
    for figure in (
        "forgery_fingerprints.png",
        "rail_network.png",
        "sweep_heatmap.png",
        "varnish_scatter.png",
    ):
        assert figure in html
