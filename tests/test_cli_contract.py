"""CLI contract tests: exit codes, output formats, and written artifacts.

Every test runs against the golden mini-project (a committed git repo) with
the process cwd inside it, so `scanner.find_root()` resolves to the fixture.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
from typer.testing import CliRunner

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fixture_project import build_git_repo
from conventionguardian.cli import app

runner = CliRunner()


@pytest.fixture()
def mini_project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = build_git_repo(tmp_path)
    monkeypatch.chdir(root)
    return root


# --- top-level -----------------------------------------------------------------


def test_help_lists_all_commands(mini_project):
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    for cmd in ("scan", "audit", "show", "apply", "verify", "log", "report",
                "init-styleguide", "adopt"):
        assert cmd in result.output


def test_unknown_command_fails(mini_project):
    result = runner.invoke(app, ["definitely-not-a-command"])
    assert result.exit_code != 0


# --- scan ----------------------------------------------------------------------


def test_scan_exit_zero_and_writes_default_config(mini_project):
    result = runner.invoke(app, ["scan"])
    assert result.exit_code == 0, result.output
    assert (mini_project / ".cg.toml").is_file()
    assert "target" in (mini_project / ".cg.toml").read_text(encoding="utf-8").lower()


def test_scan_known_target_exit_zero(mini_project):
    runner.invoke(app, ["scan"])  # seed config first
    result = runner.invoke(app, ["scan", "--target", "internal"])
    assert result.exit_code == 0, result.output
    assert ".cg.toml" in result.output


def test_scan_unknown_target_exit_two(mini_project):
    result = runner.invoke(app, ["scan", "--target", "no-such-target"])
    assert result.exit_code == 2, result.output
    assert "Unknown target" in result.output


# --- audit ---------------------------------------------------------------------


def test_audit_human_exit_zero(mini_project):
    result = runner.invoke(app, ["audit", "--no-formatter"])
    assert result.exit_code == 0, result.output
    assert "ConventionGuardian" in result.output


def test_audit_json_is_machine_readable(mini_project):
    result = runner.invoke(app, ["audit", "--json", "--no-formatter"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert set(payload) == {"root", "profile", "findings"}
    assert str(mini_project) == payload["root"]
    for key in ("languages", "formatters", "linters", "tests"):
        assert key in payload["profile"]
    assert "Python" in payload["profile"]["languages"]
    for f in payload["findings"]:
        assert {"id", "category", "severity", "path", "message",
                "conf"} <= set(f)


def test_audit_json_finding_matches_human_output_ids(mini_project):
    human = runner.invoke(app, ["audit", "--no-formatter"])
    data = json.loads(runner.invoke(app, ["audit", "--json", "--no-formatter"]).output)
    ids = [f["id"] for f in data["findings"]]
    assert ids, "fixture project must produce findings"
    for fid in ids:
        assert fid in human.output


# --- show ----------------------------------------------------------------------


def test_show_unknown_finding_exit_one(mini_project):
    result = runner.invoke(app, ["show", "Z-999"])
    assert result.exit_code == 1, result.output
    assert "No finding Z-999" in result.output


def test_show_known_finding_exit_zero(mini_project):
    data = json.loads(runner.invoke(app, ["audit", "--json", "--no-formatter"]).output)
    fid = data["findings"][0]["id"]
    result = runner.invoke(app, ["show", fid])
    assert result.exit_code == 0, result.output
    assert fid in result.output
    assert "File:" in result.output


# --- apply ---------------------------------------------------------------------


def test_apply_requires_batch_or_ids(mini_project):
    result = runner.invoke(app, ["apply"])
    assert result.exit_code == 2, result.output
    assert "Specify --batch or --ids" in result.output
    assert "safe" in result.output  # batch names are offered


def test_apply_unknown_id_exit_one(mini_project):
    result = runner.invoke(app, ["apply", "--ids", "Z-999"])
    assert result.exit_code == 1, result.output


def test_apply_dry_run_reports_changes_without_writing(mini_project):
    before = (mini_project / "sample_app" / "loose.py").read_text(encoding="utf-8")
    data = json.loads(runner.invoke(app, ["audit", "--json", "--no-formatter"]).output)
    applicable = [f["id"] for f in data["findings"] if f.get("applicable")]
    if not applicable:
        pytest.skip("fixture has no auto-fixable findings")
    result = runner.invoke(app, ["apply", "--ids", ",".join(applicable),
                                 "--dry-run", "--allow-dirty"])
    assert result.exit_code == 0, result.output
    assert "Dry run" in result.output
    after = (mini_project / "sample_app" / "loose.py").read_text(encoding="utf-8")
    assert before == after, "dry run must not write files"


def test_apply_dry_run_via_batch_formatting(mini_project):
    result = runner.invoke(app, ["apply", "--batch", "formatting",
                                 "--dry-run", "--allow-dirty"])
    assert result.exit_code == 0, result.output
    assert "Dry run" in result.output


# --- verify / log --------------------------------------------------------------


def test_log_empty_repo_exit_zero(mini_project):
    result = runner.invoke(app, ["log"])
    assert result.exit_code == 0, result.output
    assert "No apply history" in result.output


def test_verify_compiles_empty_dir_exit_zero(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    # compileall is available whenever Python is, even with no project files.
    (tmp_path / "readme.md").write_text("hi\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    result = runner.invoke(app, ["verify"])
    assert result.exit_code == 0, result.output
    assert "PASS" in result.output


# --- report --------------------------------------------------------------------


def test_report_markdown_contains_findings(mini_project):
    out = mini_project / "out-report.md"
    result = runner.invoke(app, ["report", "--out", str(out)])
    assert result.exit_code == 0, result.output
    text = out.read_text(encoding="utf-8")
    assert text.startswith("# ConventionGuardian report")
    assert "## Findings" in text


def test_report_json_is_valid(mini_project):
    out = mini_project / "out-report.json"
    result = runner.invoke(app, ["report", "--out", str(out)])
    assert result.exit_code == 0, result.output
    payload = json.loads(out.read_text(encoding="utf-8"))
    assert "findings" in payload


def test_report_defaults_to_report_md(mini_project):
    result = runner.invoke(app, ["report"])
    assert result.exit_code == 0, result.output
    assert (mini_project / "report.md").is_file()


# --- init-styleguide -----------------------------------------------------------


def test_init_styleguide_check_before_armed_exit_zero(mini_project):
    result = runner.invoke(app, ["init-styleguide", "--check"])
    assert result.exit_code == 0, result.output
    assert "not armed" in result.output


def test_init_styleguide_writes_artifacts_and_json(mini_project):
    result = runner.invoke(app, ["init-styleguide", "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["root"] == str(mini_project)
    assert payload["written"], "expected at least one artifact on a fresh project"
    assert "skipped" in payload and "notes" in payload
    for rel in payload["written"]:
        assert (mini_project / rel).is_file()


def test_init_styleguide_drift_exit_one(mini_project):
    runner.invoke(app, ["init-styleguide"])
    # Arm the artifacts into git, then drift one of them.
    import subprocess
    subprocess.run(["git", "-C", str(mini_project), "add", "-A"], check=True)
    subprocess.run(
        ["git", "-C", str(mini_project), "-c", "user.email=cg@example.com",
         "-c", "user.name=cg", "commit", "-m", "arm"],
        check=True, capture_output=True,
    )
    armed = sorted(p.name for p in mini_project.iterdir()
                   if p.is_file() and p.name not in {".cg.toml"})
    target = next((p for p in mini_project.iterdir()
                   if p.is_file() and p.name != ".cg.toml" and p.name not in {"report.md"}),
                  None)
    assert target is not None, f"no armed artifact found among {armed}"
    target.write_text("drifted content\n", encoding="utf-8")
    result = runner.invoke(app, ["init-styleguide", "--check"])
    assert result.exit_code == 1, result.output
    assert "drifted" in result.output


# --- adopt ---------------------------------------------------------------------


def test_adopt_dry_run_exit_zero(mini_project):
    result = runner.invoke(app, ["adopt", "--dry-run"])
    assert result.exit_code == 0, result.output
    assert "Dry run" in result.output
    assert "Audit basis:" in result.output


def test_adopt_dry_run_lists_artifacts(mini_project):
    result = runner.invoke(app, ["adopt", "--dry-run"])
    for rel in (".editorconfig", "STYLEGUIDE.md"):
        assert rel in result.output
