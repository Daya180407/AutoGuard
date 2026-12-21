# AutoGuard Categories

Use this file when a category needs examples, edge cases, or fix boundaries. `SKILL.md` holds the short rules.

## Status Rules

| Status | Meaning | Report placement |
|---|---|---|
| PASS | Evidence shows no issue | Not listed |
| FIXED | The agent introduced the issue and fixed it this turn | Fixed |
| NEEDS-DECISION | The issue needs user consent or is outside the fix boundary | Needs your decision |
| UNKNOWN | Evidence could not be gathered | Unresolved |

A category with no evidence is UNKNOWN. Do not treat UNKNOWN as PASS. Auto-fix only code the agent created or edited in the current turn.

## 1. Compile and Types

**Question:** Does the build pass? Do types match?

**Evidence:** Run the project build or type checker. Read the error output. If no build exists, compile the changed source with the available language tool.

**Auto-fix:** Yes, for errors the agent introduced.

**Fix boundary:** Fix only errors in code the agent changed. A pre-existing type error in an untouched file is reported, not fixed.

**Examples:**

- Syntax error: a missing closing bracket in the new function. Fix it and rerun the build.
- Type mismatch: the new caller passes `string` where `number | null` is required. Fix the caller to convert or validate first.
- Missing import: the new code uses `Path` without `from pathlib import Path`. Add the import.
- Missing build tool: mark UNKNOWN with the command you tried. Do not install a tool.

## 2. Tests

**Question:** Do existing tests still pass? Is the new behavior covered?

**Evidence:** Run the existing test suite and record the pass/fail counts. Run any test the agent wrote for this change.

**Auto-fix:** Fix failures caused by the agent's change. New tests for new code are optional. If the agent wrote a test for this change, fix that test when the change broke it.

**Fix boundary:** Do not weaken, skip, or delete an existing test to make it pass. Do not rewrite user tests to match a changed behavior. If a test encodes the old behavior and the new behavior needs consent, report NEEDS-DECISION.

**Examples:**

- Existing test expects status 401 and now gets 500. The new validation broke it. Fix the validation and rerun.
- The agent wrote a test that calls `login(null)`. It fails because the test passes the wrong shape. Fix the test the agent wrote.
- A pre-existing flaky test fails on the first run. Rerun once. If it still fails with no link to the change, report it; do not patch unrelated code.
- No test exists for the new branch. Add a test only if it is small and directly tied to the change; otherwise note that coverage is absent in the report.

## 3. Null and Empty

**Question:** What happens with null, undefined, empty string, 0, empty array, NaN, missing object key?

**Evidence:** Read the changed code and trace each input. Run a targeted test when the case is not obvious.

**Auto-fix:** Yes, for obvious guards in code the agent added.

**Fix boundary:** Add a guard at the point the new code uses the value. Do not change shared validation rules or the public return shape without consent.

**Checks:**

- Property access on an optional value: `user.email.toLowerCase()` fails when `user` or `email` is missing.
- Empty arrays: `items[0]` is undefined. Return an empty result or handle the empty case.
- Division: check for zero before dividing.
- Numeric parsing: `NaN` fails comparisons and serializes as `null` in JSON.
- Missing keys: `config.timeout` fails when the key is absent. Use a default or return an error.
- Empty strings: `trim()` before validation when whitespace must not pass.

**Examples:**

- New code: `const email = user.email.toLowerCase();`
- Auto-fix: `const email = user?.email?.trim().toLowerCase(); if (!email) return badRequest();`
- New code: `return items[0].name;`
- Auto-fix: `if (items.length === 0) return null; return items[0].name;`

## 4. Error Paths

**Question:** What if the API returns 500? File missing? Network fails? Permission denied?

**Evidence:** Read the changed code for failure handling. Use a mocked failure in a test when practical.

**Auto-fix:** Yes, for basic handling: return the correct status, catch and log the failure, show a user-facing message.

**Fix boundary:** Basic handling only. Do not invent retry policies, circuit breakers, queue systems, or new error libraries. Do not swallow errors without a log or return path.

**Checks:**

- Unhandled promise rejection or uncaught exception in a request handler.
- Client input errors mapped to 500 instead of 400 or 401.
- Downstream outage mapped to 500 instead of 503 when the service is unavailable.
- Missing file or directory read not caught.
- Silent catch with an empty block.
- Permission error exposed to the user with internal paths.

**Examples:**

- New code: `const data = await fetch(url).then(r => r.json());`
- Auto-fix: check `r.ok`, catch network errors, log the failure, and return a controlled error.
- New code: file read without handling `ENOENT`; add a clear not-found error and return 404 for a request path.
- Security-sensitive failure: report it; do not auto-fix access-control behavior.

## 5. Broken References

**Question:** Any import, file path, or symbol wrong?

**Evidence:** Read the changed imports. Use the language import resolver, compiler, or grep for the symbol.

**Auto-fix:** Yes.

**Fix boundary:** Fix paths and imports in the blast radius. Do not rename public symbols to resolve a reference.

**Examples:**

- Import path moved: `from src.utils import parse` when the file is `src/util/parse.py`. Fix the path.
- Renamed function: the agent renamed `loadConfig` to `readConfig` but one direct caller still calls `loadConfig`. Update the caller if behavior is unchanged.
- Deleted file still imported by a direct importer. Update or report based on the API impact.
- Missing export: `import { parse } from "./config"` fails because `parse` is not exported. Add the export only if it matches the intended API; otherwise report.

## 6. Sibling Callers

**Question:** Will any direct caller break?

**Evidence:** Find direct callers with grep or import resolution. Read each call site. Compare arguments, return type, thrown errors, and async behavior.

**Auto-fix:** Fix callers when behavior is preserved, such as adding an optional parameter. Report a signature change that needs user consent.

**Fix boundary:** Direct callers in the blast radius only. Do not rewrite unrelated modules.

**Checks:**

- Required parameter added: existing callers omit it.
- Parameter removed: callers still pass it.
- Return type changed: caller reads a field that no longer exists.
- Error behavior changed: caller catches a different error or expects a thrown error.
- Sync function made async: caller does not await it.
- New required option or config key with no default.

**Examples:**

- Signature: `login(user, options)` where `options` was optional and is now required. Existing callers break. Report NEEDS-DECISION.
- Signature: `formatPrice(value, currency = "USD")`. New optional parameter preserves behavior. Update no callers; PASS.
- Return shape: `getUser()` changes from `User` to `User | null`. Callers that access fields need a guard. If that changes the public contract, report it.

## 7. Dead Code

**Question:** Did the agent leave unused imports, variables, or files?

**Evidence:** Use a linter, compiler warning, or grep. Read the changed file and check each new import, variable, helper, and file.

**Auto-fix:** Yes, only for code the agent added in this turn.

**Fix boundary:** Do not remove pre-existing user code, unused exports that external users may call, or "unused" items that are referenced dynamically. Report uncertainty.

**Examples:**

- The agent added `import crypto` and never used it. Remove it.
- The agent added a local helper and left it uncalled after a refactor. Remove it if nothing else references it.
- A file existed before this turn and is now unused because of the change. Report it; do not delete it silently.
- A variable is used only in a removed branch. Remove the variable if the agent added it.

## 8. API Contract

**Question:** Did a public signature, return type, or behavior change?

**Evidence:** Compare changed public exports with the previous version. Use `git diff` when available. Read exported declarations, route handlers, CLI flags, and event payloads.

**Auto-fix:** Never. Always report and ask the user.

**Fix boundary:** Even a safe-looking addition to a public contract is reported when it changes behavior visible to callers outside the blast radius.

**Examples:**

- Exported function signature changed: added a required parameter, changed a type, or renamed the function.
- Public type renamed or its fields changed.
- HTTP response shape changed: field renamed, removed, or wrapped in a new object.
- CLI flag removed or default changed, breaking scripts.
- Error status or error body shape changed for a public endpoint.

**Report format:**

- State the old contract and the new contract.
- State who breaks.
- Give options: revert, make the change backward compatible, or update consumers with consent.

## 9. Silent Category: Security Basics

**Question:** Any SQL injection, XSS, hardcoded secret, or eval of user input?

**Evidence:** Read changed code. Use a static check where available.

**Auto-fix:** Never. Always report.

**Boundary:** This category is not counted in the 8 categories and does not appear when no issue is found. It reports only when a finding exists.

**Examples:**

- SQL built by string concatenation with user input. Use parameterized queries; report for human review.
- HTML rendered from unsanitized user input. Escape or sanitize; report.
- Hardcoded API key, password, or token in source. Report and advise rotation; do not just delete the line.
- `eval(userInput)` or dynamic code execution from request data. Report.
- `child_process.exec` with user-controlled input. Report.

## Boundary Checklist

Before marking FIXED, confirm all answers are yes:

1. Did the agent create or edit this code in the current turn?
2. Is the file inside the blast radius?
3. Does the fix preserve the public API?
4. Does the fix avoid new dependencies?
5. Does the fix stay under 10 files and 50 new lines?
6. Will the report list the fix?

If any answer is no, mark NEEDS-DECISION or leave the item unresolved.
