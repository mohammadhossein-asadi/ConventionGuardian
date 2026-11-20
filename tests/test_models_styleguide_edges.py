"""Final coverage pass: models dispatch, naming/misc finder edges, checks
timeout path, styleguide polyglot rendering and version detection."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from conventionguardian import styleguide
from conventionguardian.finders.fixers import camel_to_snake, rename_identifier
from conventionguardian.finders.misc import find_test_naming_issues
from conventionguardian.finders.naming import _style_of, find_project_naming_issues
from conventionguardian.models import (
    Category,
    Finding,
    Severity,
    ToolProfile,
    apply_fix,
)


# --- models.apply_fix dispatch -------------------------------------------------


def test_apply_fix_callable_and_string(tmp_path):
    assert apply_fix(lambda c: c.upper(), "abc") == "ABC"
    assert apply_fix("fixed", "anything") == "fixed"


def test_apply_fix_tuple_replacement():
    assert apply_fix(("a", "b"), "a c") == "b c"
    with pytest.raises(ValueError):
        apply_fix(("zzz", "b"), "no target here")


def test_apply_fix_unsupported_type():
    with pytest.raises(TypeError):
        apply_fix(42, "content")  # type: ignore[arg-type]


def test_finding_key_and_stable_suffix(tmp_path):
    f1 = Finding(category=Category.NAMING, severity=Severity.DRIFT,
                 path=tmp_path / "a.py", message="m", conf=100,
                 fix_id="naming-fn")
    f2 = Finding(category=Category.NAMING, severity=Severity.DRIFT,
                 path=tmp_path / "a.py", message="m", conf=100,
                 fix_id="naming-fn")
    assert f1.key() == f2.key()
    assert f1.stable_suffix() == f2.stable_suffix()
    assert len(f1.stable_suffix()) == 4


def test_materialize_restores_crlf_endings(tmp_path):
    p = tmp_path / "crlf.py"
    p.write_bytes(b"import os, sys\r\n\r\nx = 1\r\n")
    finding = Finding(
        category=Category.IMPORTS, severity=Severity.DRIFT, path=p,
        message="loose imports", conf=100, fix_id="imp-order",
        fix=lambda content: "import sys\nimport os\n\nx = 1\n",
    )
    ch = finding.materialize()
    assert ch is not None and ch.changed
    assert "\r\n" in ch.new_content  # dominant endings restored


def test_materialize_no_change_returns_none(tmp_path):
    p = tmp_path / "a.py"
    p.write_text("x = 1\n", encoding="utf-8")
    finding = Finding(category=Category.FORMATTING, severity=Severity.DRIFT,
                      path=p, message="m", conf=100, fix_id="f",
                      fix=lambda c: c)
    assert finding.materialize() is None


def test_read_text_replaces_bad_bytes(tmp_path):
    from conventionguardian.models import read_text
    p = tmp_path / "b.py"
    p.write_bytes(b"x = '\xff'\n")
    assert read_text(p).startswith("x =")


# --- naming finder -------------------------------------------------------------


def test_style_of_all_shapes():
    assert _style_of("_private") == "camel"       # underscore stripped
    assert _style_of("_") == "other"              # empty after strip
    assert _style_of("CONSTANT") == "screaming"
    assert _style_of("snake_case") == "snake"
    assert _style_of("PascalCase") == "pascal"
    assert _style_of("camelCase") == "camel"
    assert _style_of("x") == "camel"


def test_camel_to_snake_and_rename_identifier(tmp_path):
    assert camel_to_snake("prepareDataV2") == "prepare_data_v2"
    p = tmp_path / "m.py"
    p.write_text("def prepareData():\n    return prepareData()\n", encoding="utf-8")
    out = rename_identifier(p.read_text(encoding="utf-8"), "prepareData", "prepare_data")
    assert "prepare_data" in out and "prepareData" not in out


def test_naming_finder_reports_candidates(tmp_path):
    src_mod = tmp_path / "mod.py"
    src_mod.write_text("def prepareData():\n    pass\n\n\ndef snake_ok():\n    pass\n",
                       encoding="utf-8")
    trees = {src_mod: ast.parse(src_mod.read_text(encoding="utf-8"))}
    findings: list[Finding] = []
    find_project_naming_issues(tmp_path, trees, findings)
    assert any(f.fix_id.startswith("fn-rename:prepareData") for f in findings)


def test_naming_finder_skips_when_no_snake_anchor(tmp_path):
    p = tmp_path / "mod.py"
    p.write_text("def alpha():\n    pass\n", encoding="utf-8")
    findings: list[Finding] = []
    find_project_naming_issues(tmp_path, {p: ast.parse("def alpha():\n    pass\n")}, findings)
    assert findings == []


def test_naming_finder_oserror_read_falls_back(tmp_path, monkeypatch):
    p = tmp_path / "mod.py"
    p.write_text("def prepareData():\n    pass\n\n\ndef snake_ok():\n    pass\n",
                 encoding="utf-8")
    trees = {p: ast.parse(p.read_text(encoding="utf-8"))}

    def boom(self, *a, **k):
        raise OSError("gone")

    monkeypatch.setattr(Path, "read_text", boom)
    findings: list[Finding] = []
    find_project_naming_issues(tmp_path, trees, findings)  # must not crash
    monkeypatch.undo()


# --- misc test-file naming -----------------------------------------------------


def test_misc_test_file_naming_patterns(tmp_path):
    files = [tmp_path / "foo_test.py", tmp_path / "testfoo.py",
             tmp_path / "test_ok.py"]
    for p in files:
        p.write_text("", encoding="utf-8")
    findings: list[Finding] = []
    find_test_naming_issues(tmp_path, files, findings)
    # Only the *_test.py suffix is reportable today; test_ok.py is conforming.
    assert {f.path.name for f in findings} == {"foo_test.py"}


# --- checks timeout path -------------------------------------------------------


def test_run_checks_timeout_marks_failure(tmp_path):
    from conventionguardian import checks as checks_mod

    plan = checks_mod.CheckPlan()
    plan.commands.append([sys.executable, "-c", "import time; time.sleep(5)"])
    plan.labels.append("sleeper")
    results = checks_mod.run_checks(tmp_path, plan, timeout_s=1)
    assert not results[0].ok
    assert "timed out" in results[0].output


# --- styleguide internals ------------------------------------------------------


def test_detect_version_parses_real_python():
    version = styleguide._detect_version(sys.executable or "python")
    assert version is not None and version[0].isdigit()


def test_detect_version_missing_tool():
    assert styleguide._detect_version("cg-not-a-real-tool") is None


def _polyglot_profile(tmp_path: Path) -> ToolProfile:
    return ToolProfile(
        root=tmp_path,
        languages=["Python", "TypeScript", "Go", "Rust"],
        linters=["ESLint", "golangci-lint", "Clippy"],
        formatters=["Prettier", "rustfmt"],
        tests=["Jest"],
    )


def test_editorconfig_polyglot(tmp_path):
    files = [tmp_path / "a.py", tmp_path / "b.ts", tmp_path / "c.go",
             tmp_path / "d.rs", tmp_path / "e.css", tmp_path / "Makefile"]
    text = styleguide._editorconfig(_polyglot_profile(tmp_path), files, [])
    for block in ("[*.py]", "[*.{js,jsx,mjs,cjs,ts,tsx}]", "[*.go]",
                  "[*.rs]", "[Makefile]", "[*.{css,scss,less,html,json,yaml,yml,md}]"):
        assert block in text


def test_build_styleguide_polyglot_plan(tmp_path):
    profile = _polyglot_profile(tmp_path)
    findings = [
        Finding(category=Category.FORMATTING, severity=Severity.DRIFT,
                path=tmp_path / "a.py", message="tabs", fix_id="fmt-tabs"),
        Finding(category=Category.FORMATTING, severity=Severity.DRIFT,
                path=tmp_path / "b.py", message="quotes", fix_id="fmt-quotes"),
        Finding(category=Category.FORMATTING, severity=Severity.DRIFT,
                path=tmp_path / "c.py", message="newline", fix_id="fmt-final-newline"),
        Finding(category=Category.FORMATTING, severity=Severity.DRIFT,
                path=tmp_path / "d.py", message="long", fix_id="fmt-long-lines"),
        Finding(category=Category.DOCS, severity=Severity.OPTIONAL,
                path=tmp_path / "e.py", message="docs", fix_id=""),
    ]
    files = [tmp_path / "a.py", tmp_path / "b.ts", tmp_path / "c.go",
             tmp_path / "d.rs"]
    for p in files:
        p.write_text("", encoding="utf-8")
    plan = styleguide.build_styleguide(tmp_path, findings, profile, files)
    rendered = "\n".join(plan.artifacts.values())
    assert "setup-node@v4" in rendered and "npm install" in rendered
    assert "setup-go@v5" in rendered and "go vet" in rendered
    assert "rust-toolchain@stable" in rendered and "cargo test" in rendered
    assert "golangci-lint-action" in rendered
    assert "cargo clippy" in rendered and "cargo fmt" in rendered

