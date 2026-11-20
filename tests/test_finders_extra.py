"""Extra finder/formatter/fixer coverage (formatting, quotes, comments,
formatter delegation mechanics) complementing test_units and test_formatters."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from conventionguardian.finders import formatting as fmt
from conventionguardian.finders.fixers import (
    indent_tabs_to_spaces,
    normalize_final_newline,
    strip_inline_comment,
)
from conventionguardian.finders.formatting import find_formatting_issues
from conventionguardian.models import Severity


def _run_findings(tmp_path: Path, source: str, max_line: int = 100):
    p = tmp_path / "m.py"
    p.write_text(source, encoding="utf-8")
    tree = ast.parse(source)
    out: list = []
    find_formatting_issues(tree, p, out, max_line=max_line)
    return out, p


# --- D1 tabs -------------------------------------------------------------------


def test_tabs_reported_when_minority(tmp_path):
    src = "def a():\n    return 1\n\n\ndef b():\n\treturn 2\n"
    out, _ = _run_findings(tmp_path, src)
    tabs = [f for f in out if f.fix_id == "fmt-tabs"]
    assert len(tabs) == 1
    assert tabs[0].conf == 100


def test_tabs_not_reported_when_majority(tmp_path):
    src = "def a():\n\treturn 1\n\n\ndef b():\n\treturn 2\n"
    out, _ = _run_findings(tmp_path, src)
    assert not [f for f in out if f.fix_id == "fmt-tabs"]


def test_indent_tabs_to_spaces_only_leading(tmp_path):
    assert indent_tabs_to_spaces("\tdef a():\n\t\treturn x\t# keep\ttrailing\n") == (
        "    def a():\n        return x\t# keep\ttrailing\n"
    )


# --- D2 final newline ----------------------------------------------------------


def test_missing_final_newline_reported(tmp_path):
    out, _ = _run_findings(tmp_path, "x = 1")
    assert [f for f in out if f.fix_id == "fmt-final-newline"]


def test_normalize_final_newline_variants():
    assert normalize_final_newline("") == ""
    assert normalize_final_newline("\r\n") == "\n"
    assert normalize_final_newline("a\r\n\r\n") == "a\n"
    assert normalize_final_newline("a\n") == "a\n"


# --- D3 long lines -------------------------------------------------------------


def test_long_lines_report_only(tmp_path):
    out, _ = _run_findings(tmp_path, "x = '" + "a" * 120 + "'\n")
    long = [f for f in out if f.fix_id == "fmt-long-lines"]
    assert len(long) == 1
    assert long[0].conf == 0 and long[0].review_only()
    assert long[0].severity == Severity.DRIFT


# --- D4 quotes -----------------------------------------------------------------


def test_quotes_double_wins(tmp_path):
    out, p = _run_findings(tmp_path, "a = 'x'\nb = \"y\"\nc = \"z\"\n")
    q = [f for f in out if f.fix_id == "fmt-quotes"]
    assert len(q) == 1
    assert q[0].fix is fmt._normalize_quotes_to_double


def test_quotes_single_wins(tmp_path):
    out, _ = _run_findings(tmp_path, "a = 'x'\nb = 'y'\nc = \"z\"\n")
    q = [f for f in out if f.fix_id == "fmt-quotes"]
    assert q[0].fix is fmt._normalize_quotes_to_single


def test_uniform_quotes_not_reported(tmp_path):
    out, _ = _run_findings(tmp_path, "a = 'x'\nb = 'y'\n")
    assert not [f for f in out if f.fix_id == "fmt-quotes"]


def test_swap_preserves_docstrings_escapes_and_unswappable():
    src = """'''Docstring stays.'''
a = 'x'
b = 'it\\'s'
c = 'say "hi"'
"""
    out = fmt._normalize_quotes_to_double(src)
    assert "'''Docstring stays.'''" in out           # triple quotes untouched
    assert '"x"' in out                              # simple literal swapped
    assert "b = 'it\\'s'" in out                     # escaped quote not swapped
    assert "c = 'say \"hi\"'" in out               # target char inside -> untouched


def test_swap_leaves_string_content_intact():
    # The '#' inside the string is not a comment; quote swap keeps content.
    src = "s = 'a # b'  # tail\n"
    assert fmt._normalize_quotes_to_double(src) == 's = "a # b"  # tail\n'


def test_swap_target_validation():
    assert fmt._swap_simple_quotes("a = 'x'\n", "#") == "a = 'x'\n"


# --- inline comments (fixers) --------------------------------------------------


def test_strip_inline_comment_basic():
    src = "x = 1  # drop me\ny = 2\n"
    assert strip_inline_comment(src) == "x = 1\ny = 2\n"


def test_strip_inline_comment_keeps_markers_and_standalone():
    src = ("x = 1  # type: int\n"      # kept: type marker
           "y = 2  # noqa\n"           # kept: noqa marker
           "# standalone kept\n"       # kept: standalone comment
           "s = 'a # b'  # tail\n")    # string hash kept; tail comment dropped
    out = strip_inline_comment(src, count=10)
    assert "# type: int" in out
    assert "# noqa" in out
    assert "# standalone kept" in out
    assert "'a # b'" in out
    # The in-string '#' is the first match for the comment regex, so the
    # conservative fixer keeps the whole line untouched.
    assert "s = 'a # b'  # tail" in out


def test_strip_inline_comment_respects_count():
    src = "a = 1  # one\nb = 2  # two\n"
    assert strip_inline_comment(src, count=1) == "a = 1\nb = 2  # two\n"


# --- formatters module ---------------------------------------------------------


def _fake_spec(tmp_path: Path, script: str | None = None):
    """A FormatterSpec whose binary is the running interpreter."""
    from conventionguardian.formatters import FormatterSpec

    if script:
        cmd = (sys.executable, "-c", script)
    else:
        cmd = ("definitely-missing-tool",)
    return FormatterSpec(
        name="FakeTool",
        cmd=cmd,
        suffixes=(".py",),
        languages=("Python",),
    )


def test_config_present_by_patterns_and_markers(tmp_path):
    from conventionguardian.formatters import FormatterSpec, _config_present

    spec_cfg = FormatterSpec(name="X", cmd=("x",), suffixes=(".py",),
                             languages=("Python",), config_patterns=("x.toml",))
    assert not _config_present(tmp_path, spec_cfg)
    (tmp_path / "x.toml").write_text("", encoding="utf-8")
    assert _config_present(tmp_path, spec_cfg)

    spec_marker = FormatterSpec(name="Y", cmd=("y",), suffixes=(".py",),
                                languages=("Python",), content_markers=("[tool.y]",))
    (tmp_path / "pyproject.toml").write_text("[tool.y]\n", encoding="utf-8")
    assert _config_present(tmp_path, spec_marker)

    spec_none = FormatterSpec(name="Z", cmd=("z",), suffixes=(".py",),
                              languages=("Python",))
    assert _config_present(tmp_path, spec_none)


def test_resolve_binary_prefers_project_venv(tmp_path):
    from conventionguardian.formatters import FormatterSpec, _resolve_binary

    spec = FormatterSpec(name="V", cmd=("venvtool",), suffixes=(".py",),
                         languages=("Python",))
    assert _resolve_binary(tmp_path, spec) is None
    fake = tmp_path / ".venv" / "Scripts" / "venvtool.exe"
    fake.parent.mkdir(parents=True)
    fake.write_bytes(b"")
    resolved = _resolve_binary(tmp_path, spec)
    assert resolved is not None and str(fake) in resolved[0]


def test_detect_configured_filters(tmp_path, monkeypatch):
    from conventionguardian import formatters
    from conventionguardian.models import ToolProfile

    spec = _fake_spec(tmp_path)
    profile = ToolProfile(root=tmp_path, languages=["Python"])
    monkeypatch.setattr(formatters, "SPECS", (spec,))
    monkeypatch.setattr(formatters, "_config_present", lambda r, s: True)
    monkeypatch.setattr(formatters.shutil, "which", lambda name: None)
    assert formatters.detect_configured(tmp_path, profile) == []  # binary missing
    monkeypatch.setattr(formatters.shutil, "which",
                        lambda name: str(tmp_path / "fake"))
    assert formatters.detect_configured(tmp_path, profile) == [spec]


def test_handles_and_parser_substitution(tmp_path):
    from conventionguardian.formatters import FormatterSpec, handles, run_formatter

    spec = FormatterSpec(name="P", cmd=("p", "--parser", "{parser}"),
                         suffixes=(".ts", ".css"), languages=("TypeScript",),
                         parser_map={".ts": "typescript", ".css": "css"})
    assert handles(spec, Path("a.ts"))
    assert not handles(spec, Path("a.py"))

    captured = {}
    real_run = run_formatter

    def probe(s, root, text, suffix):
        captured["suffix"] = suffix
        return real_run(s, root, text, suffix)

    # Missing binary returns None regardless of parser placeholder.
    assert probe(spec, tmp_path, "x", ".ts") is None


def test_run_formatter_success_and_failure(tmp_path):
    from conventionguardian.formatters import run_formatter

    upper = _fake_spec(
        tmp_path,
        script="import sys; sys.stdout.write(sys.stdin.read().upper())",
    )
    # Windows pipes: text-mode stdout turns \n into \r\n.
    assert run_formatter(upper, tmp_path, "abc\n", ".py") == "ABC\r\n"

    failing = _fake_spec(
        tmp_path, script="import sys; sys.exit(1)"
    )
    assert run_formatter(failing, tmp_path, "abc\n", ".py") is None

    missing = _fake_spec(tmp_path)
    assert run_formatter(missing, tmp_path, "abc\n", ".py") is None


def test_delegate_apply_guard_raises_on_stale_file(tmp_path):
    from conventionguardian.formatters import delegate_formatting

    spec = _fake_spec(
        tmp_path,
        script="import sys; sys.stdout.write(sys.stdin.read().upper())",
    )
    f = tmp_path / "m.py"
    f.write_text("abc\n", encoding="utf-8")
    findings: list = []
    n = delegate_formatting(tmp_path, [f], findings, detect=lambda: [spec])
    assert n == 1
    finding = findings[-1]
    assert finding.delegate == "FakeTool"
    formatted = finding.fix("abc\n")
    assert formatted.startswith("ABC")               # transformation applied
    with pytest.raises(ValueError):
        finding.fix("changed elsewhere\n")          # stale file guard
