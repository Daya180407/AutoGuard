# Contributing to AutoGuard

AutoGuard is an Agent Skill: `SKILL.md` is the product, and the scripts, references, and tests support it. Keep changes small, testable, and limited to the blast radius of the request.

## Before You Edit

1. Open an issue for behavior changes that alter rules, categories, report formats, or config keys.
2. Read `SKILL.md` first. It is the source of truth for agent behavior.
3. Check whether a change belongs in `references/` instead of `SKILL.md`. Keep `SKILL.md` short and actionable.

## Rules for Changes

- No emojis in any file.
- No filler text or motivational language.
- Every rule must change agent behavior.
- `SKILL.md` and reference files stay under 500 lines each.
- `install.sh` and Python scripts stay under 200 lines each.
- Python scripts use the standard library only.
- Do not add TODO comments in v1.0.0.
- Do not invent external tools, APIs, or dependencies.
- Keep the 8 categories and their order unless the change is an accepted design change.
- Do not weaken safety rules, stop conditions, or the fix boundary.

## When You Change a Rule

Update all affected places in the same pull request:

| Change | Files to update |
|---|---|
| Category question, evidence, or fix boundary | `SKILL.md`, `references/categories.md`, `references/examples.md`, `tests/test_skill.py` |
| Trigger or bypass behavior | `SKILL.md`, `references/triggers.md`, `tests/test_skill.py` |
| Report format | `SKILL.md`, `scripts/report.py`, `references/examples.md`, `tests/test_skill.py` |
| Scope behavior | `SKILL.md`, `scripts/scope.py`, `tests/test_scope.py` |
| Config key or default | `SKILL.md`, `scripts/audit.py` if used there, `tests/test_skill.py` |
| Install behavior | `install.sh`, `tests/test_skill.py`, `README.md` if needed |

## Testing Steps

Run these commands from the repository root.

1. Install pytest if it is not available:

   ```bash
   python -m pip install pytest
   ```

2. Validate `SKILL.md` structure:

   ```bash
   python scripts/lint_skill.py SKILL.md
   ```

3. Run the test suite:

   ```bash
   pytest tests/
   ```

4. Test the local installer into a temporary home so your real agent directory is not touched:

   ```bash
   tmp_home="$(mktemp -d)"
   HOME="$tmp_home" bash install.sh --tool=claude
   test -f "$tmp_home/.claude/skills/autoguard/SKILL.md"
   ```

5. Optional script smoke checks:

   ```bash
   python scripts/scope.py . SKILL.md
   python scripts/audit.py --dry-run --changed SKILL.md .
   ```

`lint_skill.py` failures and any failing test block a pull request. The CI workflow runs the lint and test steps on Python 3.11 and 3.12 for every push and pull request.

## Script Guidelines

- Use `pathlib.Path` for file paths.
- Reject paths outside the repository in scope code.
- Keep audit helpers honest: report what was not checked as UNKNOWN, never as PASS.
- Never add auto-fix behavior to helper scripts in v1.0.0. Auto-fix is an agent action governed by the fix policy.
- Keep output deterministic so tests can assert it.

## Documentation Guidelines

- Use short sentences and the active voice.
- Use tables and short bullets for rules.
- Put detailed examples and edge cases in `references/`.
- Do not duplicate long sections between `SKILL.md` and references. Link to the reference instead.
- Example test counts must be marked as illustrative.

## Pull Request Checklist

- [ ] The change is limited to the requested scope.
- [ ] `python scripts/lint_skill.py SKILL.md` passes.
- [ ] `pytest tests/` passes with zero failures.
- [ ] `SKILL.md` stays under 500 lines and keeps the required section order.
- [ ] Scripts and `install.sh` stay under 200 lines.
- [ ] No emojis, filler text, or TODO comments were added.
- [ ] Affected reference files and tests are updated.
- [ ] The PR description states what changed and how it was tested.

## Reporting Bugs

Open an issue with:

- The agent or tool you use (Claude Code, Cursor, Windsurf, GitHub Copilot).
- The user prompt or trigger phrase.
- The expected audit behavior.
- What happened instead, including the report output.
- A minimal example when possible.

For security vulnerabilities, follow `SECURITY.md` and report privately. Do not open a public issue for a vulnerability.

## License

By contributing, you agree that your contributions are licensed under the MIT License in `LICENSE`.
