# Changelog

All notable changes to AutoGuard are documented in this file. The format follows Keep a Changelog, and the project uses Semantic Versioning.

## [1.0.0] - 2026-12-21

### Added

- `SKILL.md` with the 12 required sections, activation order, 7-step audit loop, 8 audit categories, silent Security Basics check, auto-fix policy, stop conditions, scope rules, report formats, safety overrides, configuration, safety rules, and progressive disclosure references.
- `install.sh` one-line installer for Claude Code, Cursor, Windsurf, and GitHub Copilot, with `curl` and `wget` support and automatic tool detection.
- `scripts/lint_skill.py` to validate frontmatter, trigger keywords, exact section order, emojis, placeholders, and the line limit.
- `scripts/scope.py` to resolve the blast radius: changed file, direct imports, direct importers, same-module siblings, dependent config files, and `always_in_scope` entries.
- `scripts/audit.py` with optional static checks, test execution, JSON output, and `--dry-run` support.
- `scripts/report.py` with detailed, terse, clean, and incomplete report formats.
- Reference guides for categories, triggers, examples, and anti-patterns.
- Structural and scope tests in `tests/test_skill.py` and `tests/test_scope.py`.
- GitHub Actions CI workflow that runs `lint_skill.py` and pytest on Python 3.11 and 3.12 for pushes and pull requests.
- Project documentation: `CONTRIBUTING.md`, `SECURITY.md`, `LICENSE`, and `.gitignore`.

### Notes

- `scripts/audit.py` reports what it can verify and marks other checks UNKNOWN. It does not edit files or auto-fix issues in v1.0.0.
- `scripts/scope.py` resolves static local imports for Python and JavaScript/TypeScript relative imports. It does not resolve package aliases, bundler aliases, or dynamic imports.
- Audit history, custom categories, IDE extensions, dashboards, automatic git commits, and PR creation are out of scope for v1.0.0.
