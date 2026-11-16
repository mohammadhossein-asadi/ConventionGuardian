# ConventionGuardian (مراقب قرارداد‌ها)

<div align="center">

![ConventionGuardian Logo](public/logo.png)

**ابزار خط فرمان برای حسابرسی قراردادها و ساختار پروژه با اصلاحات خودکار سبک کد**

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org/)
[![Typer](https://img.shields.io/badge/Typer-0.12-000000?logo=fastapi&logoColor=white)](https://typer.tiangolo.com/)
[![Rich](https://img.shields.io/badge/Rich-13.7-FF6B6B?logo=textual&logoColor=white)](https://github.com/Textualize/rich)
[![libCST](https://img.shields.io/badge/libCST-1.4-FF6F61?logo=python&logoColor=white)](https://libcst.readthedocs.io/)
[![Tree-sitter](https://img.shields.io/badge/Tree--sitter-0.24-8A2BE2?logo=tree-sitter&logoColor=white)](https://tree-sitter.github.io/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![PyPI](https://img.shields.io/badge/PyPI-0.1.0-blue)](https://pypi.org/project/convention-guardian/)

[🇬🇧 English](README.md) • [🇮🇷 فارسی](README.fa.md) • [📖 مستندات](#-مستندات) • [🚀 شروع سریع](#-شروع-سریع) • [🤝 مشارکت](#-مشارکت)

</div>

---

## 🌟 بررسی اجمالی

**ConventionGuardian** ابزاری قدرتمند CLI است که **کل کدبیس را برای نقض قراردادها حسابرسی** می‌کند و **مشکلات سبک کد را به صورت خودکار رفع** می‌کند بدون تغییر منطق برنامه. از **libCST** برای پایتون و **Tree-sitter** برای JavaScript/TypeScript/Go/Rust استفاده می‌کند تا تحلیل دقیق و آگاه از معناشناسی ارائه دهد.

### 🎯 چرا ConventionGuardian؟

| مشکل | راه‌حل ConventionGuardian |
|---------|--------------------------|
| سبک کد نامتسق در تیم | **حسابرسی خودکار** با گزارش‌های دقیق |
| فرمت‌بندی دستی وقت‌گیر | **اصلاحات صفر-منطق** — فقط تغییرات سبک |
| چندین زبان، چندین ابزار | **CLI یکپارچه** برای پایتون، JS/TS، Go، Rust |
| پیچیدگی ادغام CI/CD | **کدهای خروجی + خروجی JSON** برای اتوماسیون |
| مثبت‌های کاذب از لینترهای regex | **تحلیل مبتنی بر AST** — درک معنایی |

---

## ✨ ویژگی‌ها

### 🔍 **پشتیبانی چندزبانه**
| زبان |-parser | قراردادها بررسی شده |
|----------|--------|---------------------|
| **پایتون** | libCST | PEP 8، ایمپورت‌ها، تایپ هینت‌ها، داکسترینگ‌ها، نام‌گذاری |
| **جاوااسکریپت** | Tree-sitter | سبک ESLint، ایمپورت‌ها، JSDoc، نام‌گذاری |
| **تایپ‌اسکریپت** | Tree-sitter | مخصوص TS، تایپ‌ها، اینترفیس‌ها، جنریک‌ها |
| **Go** | Tree-sitter | gofmt، نام‌گذاری، هندلینگ خطا، ایمپورت‌ها |
| **Rust** | Tree-sitter | rustfmt، نام‌گذاری، اتریبیوت‌ها، ماکروها |

### 📋 **دسته‌بندی قراردادها**
- **نام‌گذاری**: snake_case، camelCase، PascalCase، UPPER_SNAKE_CASE
- **ایمپورت‌ها**: گروه‌بندی، ترتیب، اسم‌های مستعار، حذف استفاده‌نشده
- **فرمت‌بندی**: تورفتگی، طول خط، فضاهای خالی، آکولادها
- **مستندسازی**: داکسترینگ‌ها، JSDoc، rustdoc، godoc
- **تایپ هینت‌ها**: حاشیه‌نویسی‌ها، جنریک‌ها، تایپ‌های بازگشتی
- **سازماندهی**: ساختار فایل، ترتیب کلاس/تابع

### 🛠️ **امکانات CLI**
- **حالت حسابرسی**: `cg audit` — اسکن و گزارش نقض‌ها
- **حالت اصلاح**: `cg fix` — اعمال اصلاحات امن، صفر-منطق
- **حالت بررسی**: `cg check` — دوستانه CI (کد خروجی 1 در صورت نقض)
- **پیکربندی‌گرا**: تنظیمات TOML با پروفایل‌ها
- **خروجی JSON**: قابل خواندن ماشین برای CI/CD
- **پردازش موازی**: چندنخی برای سرعت

### 📊 **گزارش‌گیری**
- **جدول‌های غنی ترمینال** با رنگ‌ها و پیشرفت
- **آمار خلاصه** بر اساس دسته/شدت
- **تفکیک سطح فایل** با شماره خطوط
- **پیش‌نمایش diff** قبل از اعمال اصلاحات
- **خروجی HTML/JSON** برای مصنوعات CI

---

## 🏗️ معماری

### پشته تکنولوژی

| لایه | تکنولوژی | نسخه |
|-------|------------|---------|
| **زبان** | پایتون | 3.11+ |
| **فریم‌ورک CLI** | Typer | 0.12 |
| **UI ترمینال** | Rich | 13.7 |
| **AST پایتون** | libCST | 1.4 |
| **AST چندزبانه** | Tree-sitter | 0.24 |
| **گرامرهای Tree-sitter** | JS/TS/Go/Rust | آخرین |
| **پیکربندی** | TOML (tomli/tomli-w) | آخرین |
| **تست** | pytest | 8.0 |
| **لینتینگ** | Ruff | 0.5 |
| **بررسی تایپ** | mypy | 1.10 |
| **بسته‌بندی** | setuptools / pyinstaller | 68 / 6.8 |

### ساختار پروژه

```
ConventionGuardian/
├── src/
│   └── conventionguardian/
│       ├── __init__.py
│       ├── __main__.py           # نقطه ورود
│       ├── cli.py                # تعریف‌های CLI Typer
│       ├── commands/
│       │   ├── __init__.py
│       │   ├── create.py         # اسکفولدینگ پروژه
│       │   ├── generate.py       # تولید کد
│       │   ├── template.py       # مدیریت قالب
│       │   ├── doctor.py         # چک‌های سلامت
│       │   ├── update.py         # بروزرسانی وابستگی‌ها
│       │   ├── audit.py          # حسابرسی امنیتی
│       │   ├── format.py         # فرمت‌بندی
│       │   ├── lint.py           # لینتینگ
│       │   └── test.py           # رانر تست
│       ├── templates/
│       │   ├── __init__.py
│       │   ├── loader.py         # کشف قالب
│       │   ├── renderer.py       # رندر Jinja2
│       │   ├── validators.py     # اعتبارسنجی قالب
│       │   └── builtin/          # قالب‌های داخلی
│       │       ├── nextjs/
│       │       ├── fastapi/
│       │       ├── react-vite/
│       │       ├── go/
│       │       ├── rust/
│       │       └── python-cli/
│       ├── generators/
│       │   ├── __init__.py
│       │   ├── base.py           # ژنراتور پایه
│       │   ├── component.py
│       │   ├── api.py
│       │   ├── model.py
│       │   ├── test.py
│       │   ├── docker.py
│       │   ├── ci.py
│       │   └── docs.py
│       ├── utils/
│       │   ├── __init__.py
│       │   ├── filesystem.py
│       │   ├── git.py
│       │   ├── prompts.py        # پرامپت‌های تعاملی Rich
│       │   └── persian.py        # ابزارهای فارسی
│       └── config/
│           ├── __init__.py
│           ├── models.py         # مدل‌های پیکربندی Pydantic
│           └── loader.py         # بارگیر TOML/YAML
├── templates/                    # دایرکتوری قالب‌های کاربر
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
├── README.md
├── README.fa.md
├── LICENSE
├── CHANGELOG.md
└── CONTRIBUTING.md
```

---

## 🚀 شروع سریع

### پیش‌نیازها

- **پایتون** 3.11+
- **pip** / **pipx** / **uv**

### نصب

```bash
# از PyPI (توصیه شده)
pip install convention-guardian

# یا با pipx (جدا)
pipx install convention-guardian

# یا از منبع
git clone https://github.com/mohammadhossein-asadi/ConventionGuardian.git
cd ConventionGuardian
pip install -e .

# برای توسعه (با تمام پارسورها)
pip install -e ".[adapters]"
```

### بررسی نصب

```bash
# بررسی نسخه
cg --version
# یا
conventionguardian --version

# نمایش راهنما
cg --help
```

### استفاده پایه

```bash
# حسابرسی دایرکتوری فعلی
cg audit

# حسابرسی مسیر مشخص
cg audit ./src

# حسابرسی با خروجی JSON
cg audit --format json --output report.json

# اصلاح نقض‌ها (امن، فقط صفر-منطق)
cg fix

# اصلاح با پیش‌نمایش diff
cg fix --dry-run

# حالت بررسی (دوستانه CI، خروج با کد 1 در صورت نقض)
cg check

# بررسی زبان مشخص
cg check --language python

# استفاده از پیکربندی سفارشی
cg audit --config .cg.toml
```

---

## ⚙️ پیکربندی

فایل `.cg.toml` را در ریشه پروژه خود بسازید:

```toml
[tool.conventionguardian]
# ریشه پروژه (خودکار شناسایی می‌شود اگر تنظیم نشود)
# root = "."

# زبان‌های حسابرسی (خودکار شناسایی می‌شوند اگر تنظیم نشوند)
languages = ["python", "javascript", "typescript"]

# الگوهای خارج کردن (glob)
exclude = [
    "**/node_modules/**",
    "**/.venv/**",
    "**/__pycache__/**",
    "**/dist/**",
    "**/build/**",
    "**/*.min.js",
    "**/generated/**",
]

# پیکربندی مخصوص زبان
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

# لغو شدت قاعده
[tool.conventionguardian.rules]
# غیرفعال کردن قاعده خاص
"python.trailing_whitespace" = "off"
# تغییر شدت
"python.line_too_long" = "warning"
# فعال کردن قاعده اختیاری
"python.sort_imports" = "error"

# پروفایل‌ها برای زمینه‌های مختلف
[tool.conventionguardian.profiles.ci]
format = "json"
fail_on = "error"

[tool.conventionguardian.profiles.local]
format = "rich"
fix = true
```

---

## 🛠️ توسعه

### راه‌اندازی

```bash
git clone https://github.com/mohammadhossein-asadi/ConventionGuardian.git
cd ConventionGuardian

# ایجاد محیط مجازی
python -m venv .venv
source .venv/bin/activate  # ویندوز: .venv\Scripts\activate

# نصب در حالت توسعه
pip install -e ".[dev,adapters]"

# نصب قلاب‌های pre-commit
pre-commit install
```

### دستورات

```bash
# اجرای تست‌ها
pytest

# اجرا با پوشش
pytest --cov=conventionguardian --cov-report=html

# بررسی تایپ
mypy src/conventionguardian

# لینتینگ
ruff check src/
ruff format src/

# ساخت اجراکننده
pyinstaller --onefile src/conventionguardian/cli.py -n cg
```

---

## 🧪 تست

```bash
# تست‌های واحد
pytest tests/unit -v

# تست‌های یکپارچگی
pytest tests/integration -v

# تمام تست‌ها
pytest

# گزارش پوشش
pytest --cov=conventionguardian --cov-report=term-missing
```

---

## 📚 مستندات

| سند | توضیحات |
|----------|-------------|
| [پیکربندی](docs/CONFIGURATION.md) | مرجع کامل پیکربندی |
| [مرجع قوانین](docs/RULES_REFERENCE.md) | تمام قوانین داخلی |
| [ادغام CI](docs/CI_INTEGRATION.md) | GitHub Actions، GitLab CI، و غیره |
| [گسترش](docs/EXTENDING.md) | قوانین و پارسورهای سفارشی |

---

## 🚀 ادغام CI/CD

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

### قلاب pre-commit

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

## 🔒 تضمین‌های ایمنی

- **تغییرات صفر-منطق**: اصلاحات فقط فضای خالی، فرمت‌بندی، نام‌گذاری، ایمپورت‌ها را تغییر می‌دهند
- **اعتبارسنجی معنایی**: libCST/Tree-sitter تضمین برابری AST می‌کند
- **پیش‌نمایش پیش‌فرض**: پیش‌نمایش تمام تغییرات قبل از اعمال
- **پشتیبانی بکاپ**: فایل‌های `.bak` خودکار در صورت اصلاح
- **قوانین انتخابی**: غیرفعال کردن هر قاعده در سطح پروژه

---

## 🤝 مشارکت

ما مشارکت‌ها را خوش‌آمد می‌گوییم! لطفاً [راهنمای مشارکت](CONTRIBUTING.md) را بخوانید.

### افزودن قوانین جدید

1. کلاس قانون در `src/conventionguardian/audit/rules/<language>/` بسازید
2. `check(node)` → `List[Violation]` پیاده‌سازی کنید
3. `fix(node)` → `CSTNode` پیاده‌سازی کنید (برای libCST) یا عملیات ویرایش (Tree-sitter)
4. در `rules/__init__.py` ثبت کنید
5. تست در `tests/unit/rules/` اضافه کنید
6. در `docs/RULES_REFERENCE.md` مستند کنید

---

## 📋 نقشه راه

### ✅ تکمیل شده (v0.1)

- [x] CLI اصلی با Typer + Rich
- [x] حسابرسی پایتون از طریق libCST
- [x] حسابرسی JS/TS/Go/Rust از طریق Tree-sitter
- [x] موتور اصلاح با اعتبارسنجی ایمنی
- [x] پیکربندی TOML
- [x] گزارش JSON/Rich/HTML
- [x] ادغام CI/CD (کدهای خروجی)

### 🔄 در tiến (v0.2)

- [ ] اصلاح خودکار برای دسته‌های بیشتر قانون
- [ ] کش افزایشی ( مبتنی بر هش)
- [ ] ادغام ویرایشگر (LSP/VS Code)
- [ ] بهینه‌سازی کارایی (کارگران موازی)

### 📅 برنامه‌ریزی (v1.0)

- [ ] DSL قانون سفارشی (بدون نیاز به پایتون)
- [ ] پشتیبانی مونورپو/فضای کاری
- [ ] اشتراک سیاست تیم (پیکربندی از راه دور)
- [ ] خروجی SARIF برای GitHub Code Scanning
- [ ] سیستم پلاگین برای قوانین جامعه

---

## 📄 لایسنس

**لایسنس MIT** — برای جزئیات [LICENSE](LICENSE) را ببینید.

---

## 🙏 تشکر

- **libCST** — پارس CST پایتون توسط اینستاگرام
- **Tree-sitter** — پارس افزایشی توسط گیت‌هاب
- **Typer** — فریم‌ورک CLI توسط تیم FastAPI
- **Rich** — قالب‌بندی ترمینال توسط Textualize
- **Ruff** — لینتر سریع پایتون توسط Astral

---

## 📞 پشتیبانی و جامعه

- **مستندات**: [docs/](docs/)
- **مسائل**: [GitHub Issues](https://github.com/mohammadhossein-asadi/ConventionGuardian/issues)
- **بحث‌ها**: [GitHub Discussions](https://github.com/mohammadhossein-asadi/ConventionGuardian/discussions)
- **PyPI**: [convention-guardian](https://pypi.org/project/convention-guardian/)

---

<div align="center">

**ساخته شده با ❤️ برای توسعه‌دهندانی که به کیفیت کد اهمیت می‌دهند**

[🇬🇧 English](README.md) • [🇮🇷 فارسی](README.fa.md) • [⭐ ستاره دهید در GitHub](https://github.com/mohammadhossein-asadi/ConventionGuardian)

</div>