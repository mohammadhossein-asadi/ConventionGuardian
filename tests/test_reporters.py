"""Reporter tests: console and markdown rendering."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from conventionguardian.models import Category, Finding, Severity, ToolProfile
from conventionguardian.reporters import console as rpt
from conventionguardian.reporters import markdown as md

ROOT = Path("C:/fixture")


def _finding(**over) -> Finding:
    base = dict(
        category=Category.NAMING,
        severity=Severity.DRIFT,
        path=ROOT / "sample.py",
        message="camelCase function",
        current="prepareData",
        recommended="prepare_data",
        conf=100,
        rationale="PEP 8",
        fix_id="naming-fn",
        fix=None,
        id="N-001",
    )
    base.update(over)
    return Finding(**base)


def _profile() -> ToolProfile:
    return ToolProfile(root=ROOT, languages=["Python"], tests=["pytest"], is_git=True)


def test_summary_rows_render_values():
    rows = dict(_profile().summary_rows())
    assert rows["Languages"] == "Python"
    assert rows["Test frameworks"] == "pytest"
    assert rows["Git repo"] == "yes"


def test_markdown_empty_findings_clean_project(tmp_path: Path):
    text = md.render_markdown(tmp_path, _profile(), [])
    assert "Clean project!" in text


def test_markdown_renders_finding_sections(tmp_path: Path):
    text = md.render_markdown(tmp_path, _profile(), [_finding()])
    assert "## Findings" in text
    assert "### Naming" in text
    assert "#### N-001" in text
    assert "**Confidence:** 100%" in text
    assert "auto-applicable: no" in text  # fix is None -> manual review
    assert "- **Recommended:** prepare_data" in text


def test_markdown_auto_applicable_with_fix(tmp_path: Path):
    text = md.render_markdown(tmp_path, _profile(),
                              [_finding(fix=lambda c: c)])
    assert "auto-applicable: yes" in text


def test_markdown_manual_review_not_auto_applicable(tmp_path: Path):
    text = md.render_markdown(tmp_path, _profile(), [_finding(conf=80)])
    assert "auto-applicable: no" in text


def test_write_markdown_creates_file(tmp_path: Path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    out = tmp_path / "r.md"
    md.write_markdown(out, tmp_path, _profile(), [_finding()])
    assert out.is_file()
    assert out.read_text(encoding="utf-8").startswith("# ConventionGuardian report")


def test_console_scan_table_and_audit_capture(capsys):
    rpt.print_scan_table(_profile(), target="internal")
    out = capsys.readouterr().out
    assert "ConventionGuardian" in out
    assert "internal" in out

    rpt.print_audit([_finding()])
    out = capsys.readouterr().out
    assert "N-001" in out
    assert "prepareData" in out
    assert "confidence: 100%" in out
    assert "Selectable batches" in out


def test_console_audit_empty(capsys):
    rpt.print_audit([])
    assert "Clean project!" in capsys.readouterr().out


def test_console_finding_diff_rendered_when_fix_materializes(tmp_path, capsys, monkeypatch):
    f = tmp_path / "sample.py"
    f.write_text("def prepareData():\n    return 1\n", encoding="utf-8")
    finding = _finding(path=f, fix=lambda content: content.replace("prepareData", "prepare_data"))
    monkeypatch.chdir(tmp_path)
    rpt.print_audit([finding])
    out = capsys.readouterr().out
    assert "prepare_data" in out


def test_console_apply_result_dry_run(capsys):
    from conventionguardian.models import FileChange
    ch = FileChange(path=ROOT / "a.py", old_content="x\n", new_content="y\n", fix_id="f")
    code = rpt.print_apply_result({"dry_run": True, "changes": [ch]})
    out = capsys.readouterr().out
    assert code == 0
    assert "Dry run:" in out
    assert "a.py" in out


def test_console_apply_result_reverted_returns_one(capsys):
    code = rpt.print_apply_result({"reverted": True, "reason": "compile fail",
                                   "files": ["a.py"]})
    out = capsys.readouterr().out
    assert code == 1
    assert "REVERTED" in out
    assert "compile fail" in out


def test_console_apply_result_applied(capsys):
    code = rpt.print_apply_result({"applied": ["a.py"], "branch": "cg/x",
                                   "verified": ["compileall"], "review_only": []})
    out = capsys.readouterr().out
    assert code == 0
    assert "Applied 1 file change(s)" in out
    assert "cg/x" in out
    assert "compileall" in out


def test_console_apply_result_review_only(capsys):
    f = _finding()
    code = rpt.print_apply_result({"applied": [], "review_only": [f]})
    out = capsys.readouterr().out
    assert code == 0
    assert "manual review only" in out
