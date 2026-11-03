# ConventionGuardian (مراقب قرارداد‌ها)

<div align="center">

![ConventionGuardian Logo](public/logo.png)

**Full-project convention & structure audit with zero-logic-change pure-style fixes**

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org/)
[![Typer](https://img.shields.io/badge/Typer-0.12-000000?logo=fastapi&logoColor=white)](https://typer.tiangolo.com/)
[![Rich](https://img.shields.io/badge/Rich-13.7-FF6B6B?logo=textual&logoColor=white)](https://github.com/Textualize/rich)
[![libCST](https://img.shields.io/badge/libCST-1.4-FF6F61?logo=python&logoColor=white)](https://libcst.readthedocs.io/)
[![Tree-sitter](https://img.shields.io/badge/Tree--sitter-0.24-8A2BE2?logo=tree-sitter&logoColor=white)](https://tree-sitter.github.io/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![PyPI](https://img.shields.io/badge/PyPI-0.1.0-blue)](https://pypi.org/project/convention-guardian/)

[🇬🇧 English](#-conventionguardian-مراقب-قراردادها) • [🇮🇷 فارسی](README.fa.md) • [📖 Documentation](#-documentation) • [🚀 Quick Start](#-quick-start) • [🤝 Contributing](#-contributing)

</div>

---

## 🌟 Overview

**ConventionGuardian** is a powerful CLI tool that **audits entire codebases** for convention violations and **automatically fixes pure-style issues** without changing any logic. It uses **libCST** for Python and **Tree-sitter** for JavaScript/TypeScript/Go/Rust to provide accurate, semantic-aware analysis.

### 🎯 Why ConventionGuardian?

| Problem | ConventionGuardian Solution |
|---------|----------------------------|
| Inconsistent code style across team | **Automated audit** with detailed reports |
| Manual formatting wastes time | **Zero-logic fixes** — only style changes |
| Multiple languages, multiple tools | **Unified CLI** for Python, JS/TS, Go, Rust |
| CI/CD integration complexity | **Exit codes + JSON output** for automation |
| False positives from regex linters | **AST-based analysis** — semantic understanding |

---

## ✨ Features

### 🔍 **Multi-Language Support**
| Language | Parser | Conventions Checked |
|----------|--------|---------------------|
| **Python** | libCST | PEP 8, imports, type hints, docstrings, naming |
| **JavaScript** | Tree-sitter | ESLint-style, imports, JSDoc, naming |
| **TypeScript** | Tree-sitter | TS-specific, types, interfaces, generics |
| **Go** | Tree-sitter | gofmt, naming, error handling, imports |
| **Rust** | Tree-sitter | rustfmt, naming, attributes, macros |

### 📋 **Convention Categories**
- **Naming**: snake_case, camelCase, PascalCase, UPPER_SNAKE_CASE
- **Imports**: grouping, ordering, aliases, unused removal
- **Formatting**: indentation, line length, whitespace, braces
- **Documentation**: docstrings, JSDoc, rustdoc, godoc
- **Type Hints**: annotations, generics, return types
- **Structure**: file organization, class/function ordering

### 🛠️ **CLI Features**
- **Audit mode**: `cg audit` — scan & report violations
- **Fix mode**: `cg fix` — apply safe, zero-logic fixes
- **Check mode**: `cg check` — CI-friendly (exit code 1 on violations)
- **Config-driven**: TOML config with profiles
- **JSON output**: Machine-readable for CI/CD
- **Parallel processing**: Multi-threaded for speed

### 📊 **Reporting**
- **Rich terminal tables** with colors & progress
- **Summary statistics** by category/severity
- **File-level breakdown** with line numbers
- **Diff preview** before applying fixes
- **HTML/JSON export** for CI artifacts

---

## 🏗️ Architecture

### Tech Stack

| Layer | Technology | Version |
|-------|------------|---------|
| **Language** | Python | 3.11+ |
| **CLI Framework** | Typer | 0.12 |
| **Terminal UI** | Rich | 13.7 |
| **Python AST** | libCST | 1.4 |
| **Polyglot AST** | Tree-sitter | 0.24 |
| **Tree-sitter Grammars** | JS/TS/Go/Rust | Latest |
| **Config** | TOML (tomli/tomli-w) | Latest |
| **Testing** | pytest | 8.0 |
| **Linting** | Ruff | 0.5 |
| **Type Checking** | mypy | 1.10 |
| **Packaging** | setuptools / pyinstaller | 68 / 6.8 |

### Project Structure

```
ConventionGuardian/
├── src/
│   └── conventionguardian/
│       ├── __init__.py
│       ├── cli.py                 # Typer CLI entry point
│       ├── config/
│       │   ├── __init__.py
│       │   ├── models.py          # Pydantic config models
│       │   └── loader.py          # TOML config loader
│       ├── audit/
│       │   ├── __init__.py
│       │   ├── engine.py          # Audit orchestrator
│       │   ├── reporters.py       # Rich/JSON/HTML reporters
│       │   └── rules/
│       │       ├── __init__.py
│       │       ├── base.py        # Base rule class
│       │       ├── python/        # Python-specific rules
│       │       ├── javascript/    # JS/TS rules
│       │       ├── go/            # Go rules
│       │       └── rust/          # Rust rules
│       ├── fix/
│       │   ├── __init__.py
│       │   ├── engine.py          # Fix orchestrator
│       │   ├── transformers/      # libCST/Tree-sitter transformers
│       │   └── safety.py          # Zero-logic verification
│       ├── parsers/
│       │   ├── __init__.py
│       │   ├── python.py          # libCST parser
│       │   └── treesitter.py      # Tree-sitter parser
│       └── utils/
│           ├── __init__.py
│           ├── filesystem.py
│           └── diff.py
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
├── docs/
│   ├── CONFIGURATION.md
│   ├── RULES_REFERENCE.md
│   ├── CI_INTEGRATION.md
│   └── EXTENDING.md
├── pyproject.toml
├── .cg.toml                       # Default config
├── README.md
├── README.fa.md
├── LICENSE
├── CHANGELOG.md
└── CONTRIBUTING.md
```

---

## 🚀 Quick Start

### Prerequisites

- **Python** 3.11+
- **pip** / **pipx** / **uv**

### Installation

```bash
# From PyPI (recommended)
pip install convention-guardian

# Or with pipx (isolated)
pipx install convention-guardian

# Or from source
git clone https://github.com/mohammadhossein-asadi/ConventionGuardian.git
cd ConventionGuardian
pip install -e .

# For development (with all parsers)
pip install -e ".[adapters]"
```

### Verify Installation

```bash
# Check version
cg --version
# or
conventionguardian --version

# Show help
cg --help
```

### Basic Usage

```bash
# Audit current directory
cg audit

# Audit specific path
cg audit ./src

# Audit with JSON output
cg audit --format json --output report.json

# Fix violations (safe, zero-logic only)
cg fix

# Fix with diff preview
cg fix --dry-run

# Check mode (CI-friendly, exits 1 on violations)
cg check

# Check specific language
cg check --language python

# Use custom config
cg audit --config .cg.toml
```

---

## ⚙️ Configuration

Create `.cg.toml` in your project root:

```toml
[tool.conventionguardian]
# Project root (auto-detected if not set)
# root = "."

# Languages to audit (auto-detected if not set)
languages = ["python", "javascript", "typescript"]

# Exclude patterns (glob)
exclude = [
    "**/node_modules/**",
    "**/.venv/**",
    "**/__pycache__/**",
    "**/dist/**",
    "**/build/**",
    "**/*.min.js",
    "**/generated/**",
]

# Per-language configuration
[tool.conventionguardian.python]
line_length = 100
import_order = "pycharm"  # pycharm | google | alphabetical
docstring_style = "google"  # google | numpy | sphinx
type_hints = true
naming_convention = "pep8"

[tool.conventionguardian.javascript]
line_length = 100
semicolons = true
quotes = "single"  # single | double
trailing_commas = "es5"  # es5 | none | all
jsx_quotes = "double"

[tool.conventionguardian.typescript]
extends = "javascript"
strict_types = true
explicit_return_types = "public"  # public | all | none

[tool.conventionguardian.go]
line_length = 120
tab_width = 4

[tool.conventionguardian.rust]
edition = "2021"
max_width = 100

# Rule severity overrides
[tool.conventionguardian.rules]
# Disable specific rule
"python.trailing_whitespace" = "off"
# Change severity
"python.line_too_long" = "warning"
# Enable optional rule
"python.sort_imports" = "error"

# Profiles for different contexts
[tool.conventionguardian.profiles.ci]
format = "json"
fail_on = "error"

[tool.conventionguardian.profiles.local]
format = "rich"
fix = true
```

---

## 🛠️ Development

### Setup

```bash
git clone https://github.com/mohammadhossein-asadi/ConventionGuardian.git
cd ConventionGuardian

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install in development mode
pip install -e ".[dev,adapters]"

# Install pre-commit hooks
pre-commit install
```

### Commands

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=conventionguardian --cov-report=html

# Type check
mypy src/conventionguardian

# Lint
ruff check src/
ruff format src/

# Build executable
pyinstaller --onefile src/conventionguardian/cli.py -n cg
```

---

## 🧪 Testing

```bash
# Unit tests
pytest tests/unit -v

# Integration tests
pytest tests/integration -v

# All tests
pytest

# Coverage report
pytest --cov=conventionguardian --cov-report=term-missing
```

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [Configuration](docs/CONFIGURATION.md) | Complete config reference |
| [Rules Reference](docs/RULES_REFERENCE.md) | All built-in rules |
| [CI Integration](docs/CI_INTEGRATION.md) | GitHub Actions, GitLab CI, etc. |
| [Extending](docs/EXTENDING.md) | Custom rules & parsers |

---

## 🚀 CI/CD Integration

### GitHub Actions

```yaml
# .github/workflows/conventionguardian.yml
name: ConventionGuardian
on: [push, pull_request]
jobs:
  audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - run: pip install convention-guardian
      - run: cg check --profile ci
```

### GitLab CI

```yaml
# .gitlab-ci.yml
conventionguardian:
  image: python:3.12
  script:
    - pip install convention-guardian
    - cg check --profile ci
  artifacts:
    reports:
      codequality: cg-report.json
```

### Pre-commit Hook

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/mohammadhossein-asadi/ConventionGuardian
    rev: v0.1.0
    hooks:
      - id: conventionguardian
        name: ConventionGuardian
        entry: cg fix
        language: system
        types: [python, javascript, typescript, go, rust]
```

---

## 🔒 Safety Guarantees

- **Zero-logic changes**: Fixes only modify whitespace, formatting, naming, imports
- **Semantic verification**: libCST/Tree-sitter ensures AST equivalence
- **Dry-run by default**: Preview all changes before applying
- **Backup support**: Automatic `.bak` files on fix
- **Selective rules**: Disable any rule per-project

---

## 🤝 Contributing

We welcome contributions! Please read our [Contributing Guide](CONTRIBUTING.md) first.

### Adding New Rules

1. Create rule class in `src/conventionguardian/audit/rules/<language>/`
2. Implement `check(node)` → `List[Violation]`
3. Implement `fix(node)` → `CSTNode` (for libCST) or edit operations (Tree-sitter)
4. Register in `rules/__init__.py`
5. Add tests in `tests/unit/rules/`
6. Document in `docs/RULES_REFERENCE.md`

---

## 📋 Roadmap

### ✅ Completed (v0.1)

- [x] Core CLI with Typer + Rich
- [x] Python audit via libCST
- [x] JS/TS/Go/Rust audit via Tree-sitter
- [x] Fix engine with safety verification
- [x] TOML configuration
- [x] JSON/Rich/HTML reporting
- [x] CI/CD integration (exit codes)

### 🔄 In Progress (v0.2)

- [ ] Auto-fix for more rule categories
- [ ] Incremental caching (hash-based)
- [ ] Editor integration (LSP/VS Code)
- [ ] Performance optimization (parallel workers)

### 📅 Planned (v1.0)

- [ ] Custom rule DSL (no Python required)
- [ ] Monorepo/workspace support
- [ ] Team policy sharing (remote config)
- [ ] SARIF output for GitHub Code Scanning
- [ ] Plugin system for community rules

---

## 📄 License

**MIT License** — See [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

- **libCST** — Python CST parser by Instagram
- **Tree-sitter** — Incremental parsing by GitHub
- **Typer** — CLI framework by FastAPI team
- **Rich** — Terminal formatting by Textualize
- **Ruff** — Fast Python linter by Astral

---

## 📞 Support & Community

- **Documentation**: [docs/](docs/)
- **Issues**: [GitHub Issues](https://github.com/mohammadhossein-asadi/ConventionGuardian/issues)
- **Discussions**: [GitHub Discussions](https://github.com/mohammadhossein-asadi/ConventionGuardian/discussions)
- **PyPI**: [convention-guardian](https://pypi.org/project/convention-guardian/)

---

<div align="center">

**Built with ❤️ for developers who care about code quality**

[🇬🇧 English](README.md) • [🇮🇷 فارسی](README.fa.md) • [⭐ Star us on GitHub](https://github.com/mohammadhossein-asadi/ConventionGuardian)

</div>