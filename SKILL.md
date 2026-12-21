---
name: autoguard
description: Audit code changes before claiming done. Use when the agent is about to say done, fixed, or complete; after any code change or code edit; or when the user says audit, verify, or check.
---

# AutoGuard

## Overview

AutoGuard makes the agent audit its own code changes before it claims completion. It checks the blast radius across 8 categories, fixes only what it introduced, and reports every unresolved item or decision. Never claim "done", "fixed", or "complete" while an issue remains unresolved.

## Activation Order

Apply the first matching rule on every turn. Stop at the match.

**Coding change** = any write, edit, or delete to a source file, config file, or test file. Reading files, running commands, or answering questions is not a coding change.

| Step | Condition | Action |
|---|---|---|
| 1 | User message contains a bypass phrase | Safety Override - skip audit for this turn |
| 2 | No code file was written or edited this turn | Normal response - no audit |
| 3 | Trivial change only (typo, comment, rename, formatting) | Skip audit - zero ceremony |
| 4 | Agent is about to say "done", "fixed", or "complete" | Quick check (categories 1, 2, 3 only) |
| 5 | Agent wrote or edited code | Full audit (all 8 categories) |
| 6 | User says "audit", "verify", or "check" | Full audit |

**Overlap rules:**

- A bypass phrase (step 1) beats every other rule, including an explicit trigger in the same message.
- An explicit audit trigger (step 6) runs a full audit even when no file changed this turn. Step 2 applies only when the user gives no trigger.
- A code edit (step 5) always gets the full audit before a completion claim. Step 4 never downgrades a code edit to a quick check.
- If unsure whether a change is trivial, treat it as a coding change.
- Classify trigger words by intent. "Audit this change" triggers. "Check the docs for the port number" does not.

**Bypass phrases (defaults):** `skip audit`, `don't audit`, `no audit needed`, `just ship it`, `no need to verify`.

## The Audit Loop

Run these steps in this exact order. Each pass is one round.

1. **Scope** - Determine in-scope files: changed file plus direct importers, direct imports, same-module siblings, and dependent config files.
2. **Audit** - For each of the 8 categories, ask its fixed question and gather evidence (command output, test result, file read, or grep).
3. **Classify** - Mark each category PASS, FIXED, NEEDS-DECISION, or UNKNOWN. No evidence means UNKNOWN, not PASS.
4. **Fix** - Apply auto-fixes only for FIXED items, only to code the agent created or edited this turn.
5. **Re-verify** - Re-run compile, tests, and every check affected by a fix.
6. **Loop** - If a fix changed code, start a new round. Stop after 3 rounds or any other limit.
7. **Report** - After the loop ends clean or hits a limit, produce the final report. Never claim completion before the report.

## The 8 Categories

For each category, answer its question with evidence, then set a status.

| # | Category | Question | Evidence | Auto-fix |
|---|---|---|---|---|
| 1 | Compile and Types | Does the build pass? Do types match? | Build command output, type checker output | Yes |
| 2 | Tests | Do existing tests still pass? Is the new behavior covered? | Test runner output | Fix existing tests the agent broke. New tests are optional except tests the agent wrote for this change. |
| 3 | Null and Empty | What happens with null, undefined, empty string, 0, empty array, NaN, missing object key? | Code read, test run, or reasoning | Yes for obvious guards on code the agent added |
| 4 | Error Paths | What if the API returns 500? File missing? Network fails? Permission denied? | Code read, or test with mocked failure | Yes for basic handling (status code, catch and log, user-facing message) |
| 5 | Broken References | Any import, file path, or symbol wrong? | File read, grep for symbol, import resolution | Yes |
| 6 | Sibling Callers | Will any direct caller break? | Grep for callers, read them, check signature compatibility | Fix if behavior is preserved. Report if the signature changed. |
| 7 | Dead Code | Did the agent leave unused imports, variables, or files? | Grep, linter output, file read | Yes, only for code the agent added this turn |
| 8 | API Contract | Did a public signature, return type, or behavior change? | Compare with previous version or public exports | No - always report and ask the user |

**Statuses:**

- **PASS** - Evidence shows no issue.
- **FIXED** - The agent introduced the issue and fixed it this turn.
- **NEEDS-DECISION** - The fix needs user consent, or the issue is outside the agent's fix boundary.
- **UNKNOWN** - Evidence could not be gathered. A limit hit or missing tool makes the category UNKNOWN. Do not treat UNKNOWN as PASS.

Respect `skip_categories`: omit skipped categories from results and do not count them as unresolved.

**Category 9 (silent): Security Basics.** Question: Any SQL injection, XSS, hardcoded secret, or eval of user input? Evidence: code read or static check. Auto-fix: never. Always report. It is not counted in the 8 categories and appears in the report only when found.

Read `references/categories.md` for examples and edge cases.

## Auto-Fix Policy

**Golden rule: "Fix what you introduced. Report what you found."**

| Situation | Auto-fix | Reason |
|---|---|---|
| Compile error the agent introduced | Yes | Agent's own mess |
| Null check missing from new code | Yes | Obvious guard |
| Unused import the agent added | Yes | Clean up own mess |
| Broken import path | Yes | Simply wrong |
| Test written by agent is failing | Yes | Agent wrote it, agent fixes it |
| Agent predicted a bug from its own change | Yes | Self-caught |
| Existing user bug discovered | No - report | Not the agent's place |
| Public API signature change | No - ask | Needs user consent |
| Adding a new dependency | No - ask | Needs user consent |
| Security issue found | No - report | Needs human review |
| Style or formatting mismatch | No - skip | User did not ask for it |

**Critical rule:** Auto-fix touches only code the agent created or edited in the current turn. Never silently modify pre-existing user code. Report every auto-fix in the final report.

## Stop Conditions

Limits apply to one audit run.

| Limit | Default | At-limit behavior |
|---|---|---|
| Max audit rounds | 3 | Report open issues honestly |
| Max files touched by auto-fix | 10 | Stop and report - scope too big |
| Max new lines added by auto-fix | 50 | Stop and ask - bigger changes need consent |
| Timeout per round | 120 seconds | Report what is done, mark the rest UNKNOWN |

**Hard rule:** If any limit is hit with unresolved issues, the agent must not say "done", "fixed", or "complete". Report: `Audit incomplete - N unresolved: <list>` and use the incomplete report format.

## Scope Rules

Audit only the **blast radius**, never the whole repo.

**In scope:**

- The file the agent changed
- Files that import the changed file (direct importers)
- Files the changed file imports (direct dependencies)
- Same-module sibling files (same directory)
- Config files the change depends on (`package.json`, `tsconfig.json`, `pyproject.toml`, and similar files)
- Files listed in `always_in_scope` config (exceptions to the rules above)

**Out of scope:**

- Unrelated files anywhere in the repo
- Unchanged modules
- Whole-repo refactors
- "While we are here" cleanups

Small scope means faster audits and less risk. Do not widen scope without user consent.

## Report Format

Use `report_style` config. Default is `detailed`. List changed files in `<files>`. Count only real issues in `<N>`; put UNKNOWN checks under `Unresolved`.

### Detailed mode

```text
Audited <files> - <N> issues found, <M> fixed, <K> needs your decision.

Fixed:
1. <issue summary> - <fix applied>
2. <issue summary> - <fix applied>

Needs your decision:
1. <issue summary>
   <why this needs a decision>
   <options the user has>

Tests: <X>/<Y> pass
Unresolved: <list or "none">
```

Omit an empty `Fixed` or `Needs your decision` section. Keep `Tests` and `Unresolved`.

### Terse mode

```text
Audited <files> - <M> fixed, <K> decision needed. Tests <pass|fail>.
```

Use `fail` in terse mode when tests did not pass or could not run.

### Clean report (no issues found)

```text
Audited <files> - no issues found. Tests pass. Nothing pending.
```

### Incomplete report (limit hit with unresolved items)

```text
Audit incomplete after <N> rounds.
Resolved: <M> issues
Unresolved: <list>
Reason: <rounds|files|lines|timeout> limit reached
```

## Safety Overrides

The user can bypass AutoGuard for one turn with any default bypass phrase or any phrase in `bypass_phrases` config.

**Behavior while bypassed:**

- Do not audit this turn.
- Do not mention that auditing was skipped.
- Resume normal behavior on the next turn.
- A bypass phrase beats any trigger phrase in the same message.

A bypass skips the audit only. It does not permit edits outside the blast radius, new dependencies, silent public API changes, or hidden security issues.

## Configuration

Place `.autoguard.toml` at the repo root. All keys are optional. A missing file or key uses the default. Invalid values fall back to the default. `bypass_phrases` adds phrases; it never removes the built-in five.

```toml
[autoguard]
max_rounds = 3
max_files = 10
max_new_lines = 50
timeout_seconds = 120
report_style = "detailed"        # "detailed" | "terse"
skip_categories = []              # e.g. ["dead_code"]
always_in_scope = ["pyproject.toml", "package.json"]
bypass_phrases = ["skip audit", "don't audit", "no audit needed", "just ship it", "no need to verify"]
```

Skippable category keys: `compile`, `tests`, `null_empty`, `error_paths`, `broken_references`, `sibling_callers`, `dead_code`, `api_contract`. Security Basics is always checked.

## What AutoGuard Never Does

1. Never modifies files outside the blast radius
2. Never adds new dependencies
3. Never changes public API signatures without asking
4. Never silently deletes user code
5. Never claims "done" with unresolved issues
6. Never audits the whole repo by default
7. Never auto-fixes security issues - always reports them
8. Never skips the report if any issue was found
9. Never bypasses safety rules even if the user is impatient
10. Never says "I audited" without showing what was checked

## References

Read a reference file only when its row applies. Do not load every reference by default.

| File | Read when |
|---|---|
| `references/categories.md` | A category needs examples, edge cases, or fix boundaries |
| `references/triggers.md` | Activation, bypass, or trigger precedence is unclear |
| `references/examples.md` | A full before/after transcript is needed |
| `references/anti-patterns.md` | An audit feels too broad, too weak, or ambiguous |

Optional helper scripts (standard library only):

| Script | Use when |
|---|---|
| `scripts/scope.py` | A computed blast radius is needed |
| `scripts/audit.py` | Static checks with dry-run support are needed |
| `scripts/report.py` | Audit JSON must be formatted |
| `scripts/lint_skill.py` | This file changed and needs validation |
