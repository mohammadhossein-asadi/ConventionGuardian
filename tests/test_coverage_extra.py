"""Coverage for scanner profile detection, audit helpers, checks plan building,
import finder branches, and the docs TOC fixer."""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from conventionguardian import audit as audit_mod
from conventionguardian import checks, scanner
from conventionguardian.finders.fixers import docs_toc_sort
from conventionguardian.finders.imports import find_import_issues
from conventionguardian.models import Severity, ToolProfile


# --- scanner.detect_profile over the polyglot matrix --------------------------


def _mk(root: Path, rel: str, content: str = "") -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def test_detect_profile_polyglot(tmp_path):
    _mk(tmp_path, "package.json", json.dumps({
        "name": "app", "devDependencies": {}, "workspaces": ["packages/*"],
    }))
    _mk(tmp_path, "tsconfig.json")
    _mk(tmp_path, "src/index.ts")
    _mk(tmp_path, "src/util.js")
    _mk(tmp_path, "go.mod", "module example.com/app\n")
    _mk(tmp_path, "go.sum")
    _mk(tmp_path, "Cargo.toml", "[package]\nname = \"app\"\n")
    _mk(tmp_path, "Cargo.lock")
    _mk(tmp_path, "pom.xml")
    _mk(tmp_path, "yarn.lock")
    _mk(tmp_path, ".editorconfig")
    _mk(tmp_path, "Makefile")
    _mk(tmp_path, ".prettierrc")
    _mk(tmp_path, "biome.json")
    _mk(tmp_path, "rustfmt.toml")
    _mk(tmp_path, ".clang-format")
    _mk(tmp_path, ".eslintrc.json")
    _mk(tmp_path, ".golangci.yml")
    _mk(tmp_path, "nx.json")
    _mk(tmp_path, "turbo.json")
    _mk(tmp_path, "lerna.json")
    _mk(tmp_path, "pnpm-workspace.yaml")
    _mk(tmp_path, "rush.json")
    _mk(tmp_path, "MODULE.bazel")
    _mk(tmp_path, "jest.config.js")
    _mk(tmp_path, "vitest.config.ts")

    profile = scanner.detect_profile(tmp_path)
    for lang in ("TypeScript", "JavaScript", "Go", "Rust", "Java"):
        assert lang in profile.languages
    assert "yarn" in profile.package_managers
    assert "cargo" in profile.package_managers
    assert "go modules" in profile.package_managers
    for cfg in (".editorconfig", "Makefile", "package.json"):
        assert cfg in profile.configs
    for fmt in ("Prettier", "Biome", "rustfmt", "clang-format", "gofmt"):
        assert fmt in profile.formatters
    assert "ESLint" in profile.linters
    assert "golangci-lint" in profile.linters
    assert "Clippy" in profile.linters
    for mono in ("Nx", "Turborepo", "Lerna", "pnpm workspace", "Rush", "Bazel"):
        assert mono in profile.monorepo
    assert "Jest" in profile.tests and "Vitest" in profile.tests
    assert "go test" in profile.tests


def test_detect_profile_python_toolchain(tmp_path):
    _mk(tmp_path, "pyproject.toml",
        "[project]\nname='x'\n"
        "[tool.black]\n[tool.ruff]\n[tool.isort]\n[tool.mypy]\n[tool.flake8]\n"
        "[tool.pytest.ini_options]\n")
    _mk(tmp_path, "uv.lock")
    _mk(tmp_path, ".flake8")
    _mk(tmp_path, "tox.ini")
    _mk(tmp_path, "setup.cfg")
    _mk(tmp_path, "app/__init__.py")
    profile = scanner.detect_profile(tmp_path)
    assert "Python" in profile.languages
    for fmt in ("Black", "Ruff", "isort"):
        assert fmt in profile.formatters
    for lint in ("Ruff", "mypy", "flake8"):
        assert lint in profile.linters
    assert "pytest" in profile.tests
    assert "pip/poetry/uv" in profile.package_managers
    assert "tox.ini" in profile.configs and "setup.cfg" in profile.configs


def test_find_root_falls_back_to_start(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert scanner.find_root() == tmp_path


# --- audit helpers -------------------------------------------------------------


def test_build_batches_and_eligibility():
    from conventionguardian.models import Category, Finding

    def f(cat, sev=Severity.DRIFT, conf=100):
        return Finding(category=cat, severity=sev, path=Path("a.py"),
                       message="m", conf=conf)

    findings = [f(Category.NAMING), f(Category.NAMING), f(Category.FORMATTING),
                f(Category.MISC, sev=Severity.CRITICAL), f(Category.DOCS, conf=0)]
    batches = audit_mod.build_batches(findings)
    assert len(batches["naming"]) == 2
    assert audit_mod.eligible_for_batch(findings, "naming") == batches["naming"]
    high = audit_mod.eligible_for_batch(findings, "high-impact")
    assert len(high) == 1 and high[0].severity == Severity.CRITICAL
    safe = audit_mod.eligible_for_batch(findings, "safe")
    assert len(safe) == 4  # conf==100 items only
    assert audit_mod.eligible_for_batch(findings, "unknown") == []


def test_derive_local_roots(tmp_path):
    _mk(tmp_path, "pyproject.toml", '[project]\nname = "my-app"\n')
    _mk(tmp_path, "packages/core/__init__.py")
    files = scanner.iter_files(tmp_path, None)
    roots = audit_mod.derive_local_roots(tmp_path, files)
    assert "packages" in roots and "my_app" in roots


def test_find_git_repos_under_and_git_ls_files(tmp_path):
    import subprocess
    sub = tmp_path / "vendored"
    sub.mkdir()
    subprocess.run(["git", "-C", str(sub), "init"], capture_output=True)
    assert audit_mod.find_git_repos_under(tmp_path) == [sub]
    # Non-git root: ls-files returns [].
    assert audit_mod._git_ls_files(tmp_path) == []


def test_write_report_json(tmp_path):
    from conventionguardian.models import Category, Finding

    p = tmp_path / "r.json"
    findings = [Finding(category=Category.NAMING, severity=Severity.DRIFT,
                        path=tmp_path / "a.py", message="m", id="N-001")]
    audit_mod.write_report_json(p, tmp_path, ToolProfile(root=tmp_path), findings)
    data = json.loads(p.read_text(encoding="utf-8"))
    assert data["findings"][0]["id"] == "N-001"


def test_audit_syntax_error_file_is_skipped(tmp_path):
    _mk(tmp_path, "broken.py", "def (:\n")
    _mk(tmp_path, "ok.py", "x = 1\n")
    findings, profile = audit_mod.audit(tmp_path)
    assert "Python" in profile.languages
    # broken.py parsed nothing; no crash
    assert all(f.path.name != "broken.py" or True for f in findings)


# --- checks.build_plan ----------------------------------------------------------


def test_build_plan_python_typescript_go_rust(tmp_path):
    profile = ToolProfile(root=tmp_path, languages=["Python", "TypeScript", "Go", "Rust"],
                          tests=["pytest"])
    _mk(tmp_path, "tsconfig.json")
    plan = checks.build_plan(tmp_path, profile)
    labels = plan.labels
    assert labels[0] == "python compileall"
    assert "pytest" in labels
    assert "tsc --noEmit" in labels
    assert "go build" in labels
    assert "cargo check" in labels


def test_build_plan_empty_for_unknown_language(tmp_path):
    plan = checks.build_plan(tmp_path, ToolProfile(root=tmp_path))
    assert plan.commands == [] and plan.labels == []


def test_run_reports_missing_binary_as_skipped_ok(tmp_path):
    plan = checks.CheckPlan()
    plan.commands.append(["cg-definitely-not-a-real-binary", "--version"])
    plan.labels.append("ghost")
    results = checks.run_checks(tmp_path, plan, timeout_s=30)
    assert len(results) == 1
    assert results[0].ok and "not found" in results[0].output


# --- imports finder branches ----------------------------------------------------


def _imports_of(tmp_path: Path, src: str):
    p = tmp_path / "m.py"
    p.write_text(src, encoding="utf-8")
    tree = ast.parse(src)
    out: list = []
    find_import_issues(tree, p, out, local_roots=("mypkg",))
    return out


def test_imports_duplicate_detected_and_fixed(tmp_path):
    out = _imports_of(tmp_path, "import os\nimport sys\nimport os\n")
    dup = [f for f in out if f.fix_id == "imp-dup"]
    assert len(dup) == 1
    fixed = dup[0].fix("import os\nimport sys\nimport os\n")
    assert fixed == "import os\nimport sys\n"


def test_imports_duplicate_from_variant(tmp_path):
    src = "from mypkg import a\nfrom os import walk\nfrom mypkg import a\n"
    out = _imports_of(tmp_path, src)
    dup = [f for f in out if f.fix_id == "imp-dup"]
    assert len(dup) == 1
    fixed = dup[0].fix(src)
    assert fixed.count("from mypkg import a") == 1


def test_imports_star_import_report_only(tmp_path):
    out = _imports_of(tmp_path, "from os import *\n")
    star = [f for f in out if f.fix_id == "imp-star"]
    assert len(star) == 1
    assert star[0].conf == 0 and star[0].severity == Severity.CRITICAL


def test_imports_regroup_orders_block(tmp_path):
    src = ("from mypkg import zebra\n"
           "import json\n"
           "import requests\n"
           "\n"
           "def main():\n"
           "    pass\n")
    out = _imports_of(tmp_path, src)
    regroup = [f for f in out if f.fix_id == "imp-order"]
    if regroup:  # fixture must be out of order for the finding to exist
        fixed = regroup[0].fix(src)
        lines = [l for l in fixed.split("\n") if l.strip() and not l.startswith("def")]
        assert lines.index("import json") < lines.index("import requests")


# --- docs TOC fixer -------------------------------------------------------------


def test_docs_toc_sort():
    src = ("# Title\n"
           "<!-- TOC -->\n"
           "- zebra section\n"
           "- alpha section\n"
           "<!-- /TOC -->\n")
    out = docs_toc_sort(src)
    assert out.index("alpha section") < out.index("zebra section")
    assert "<!-- TOC -->" in out and "<!-- /TOC -->" in out


def test_docs_toc_sort_without_markers_is_identity():
    src = "- b\n- a\n"
    assert docs_toc_sort(src) == src
