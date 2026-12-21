# AutoGuard Examples

Five before/after transcripts. Test counts are illustrative.

## 1. Clean

**Before**

```text
User: Make parse_port reject values above 65535.

Agent edits config.py. The change adds a bound check and an error message.
Agent is about to reply: "Done. parse_port now rejects invalid ports."
```

**What the agent does**

- Applies activation step 5: a code file was edited, so run the full audit.
- Scope: `config.py`, its direct importers, same-directory siblings, and `pyproject.toml`.
- Runs the build and tests. Reads the changed code for null, empty, and error paths.
- Checks imports, callers, dead code, and public exports. No issue found.

**After**

```text
Audited config.py - no issues found. Tests pass. Nothing pending.
```

The agent sends the report with the change summary. It does not claim "done" before the audit finishes.

## 2. Auto-Fixed

**Before**

```text
User: Fix login so empty passwords return 400.

Agent edits api/login.ts:
- adds an empty-password check
- adds an unused crypto import
- calls user.email.toLowerCase() without checking for a missing email

Agent is about to reply: "Fixed. Empty passwords now return 400."
```

**Round 1**

| Category | Result |
|---|---|
| Compile and Types | PASS |
| Tests | FAIL - the new empty-email test gets 500 instead of 401 |
| Null and Empty | FIXED NEEDED - `user.email.toLowerCase()` throws when email is missing |
| Error Paths | PASS |
| Broken References | PASS |
| Sibling Callers | PASS |
| Dead Code | FIXED NEEDED - unused `crypto` import |
| API Contract | PASS |

**Auto-fix**

The agent edits only `api/login.ts`, which it changed this turn:

1. Adds a guard for missing `user` or `email`, returns 401.
2. Removes the unused `crypto` import.

**Round 2**

Re-runs compile and tests. All checks pass. The loop ends because the fixes changed code and the new round is clean.

**After**

```text
Audited api/login.ts - 2 issues found, 2 fixed, 0 needs your decision.

Fixed:
1. Missing email crashed before validation - added a guard that returns 401
2. Unused import 'crypto' - removed

Tests: 26/26 pass
Unresolved: none
```

**Why this follows the policy:** both fixes touch code the agent introduced. No user code changed. The report lists every fix.

## 3. Decision Needed

**Before**

```text
User: Make login return a specific error code for an empty password.

Agent edits src/api/login.ts and returns 400 with a new error body:
  {"error": {"code": "INVALID_PASSWORD", "message": "Password is required"}}

The previous public response body was:
  {"error": "Password is required"}
```

**Round 1**

The agent also adds a missing guard for a null request body and fixes it. The remaining issue is the public error body change, which category 8 forbids auto-fixing.

**After**

```text
Audited src/api/login.ts - 2 issues found, 1 fixed, 1 needs your decision.

Fixed:
1. Null request body threw a server error - added a guard that returns 400

Needs your decision:
1. POST /login error body changed from a string to an object with code and message.
   This is a public response shape change; clients that read error as a string will break.
   Options: keep the old string shape, add the new fields beside the old field with a deprecation path, or update API consumers and docs.

Tests: 25/25 pass
Unresolved: public error response shape for POST /login
```

**Why this follows the policy:** the agent does not change the public contract on its own. It asks with concrete options and does not claim completion.

## 4. Incomplete

**Before**

```text
User: Rename formatPrice to formatCurrency and update every caller.

Agent edits pricing.py, checkout.py, invoice.js, and reports.js.
After three rounds, two call sites still fail type checks and one helper is unused.
```

**Rounds**

- Round 1: fixes broken imports in two files.
- Round 2: fixes one caller, finds another caller with a different return type assumption.
- Round 3: reaches the round limit while two items remain unresolved.

**After**

```text
Audit incomplete after 3 rounds.
Resolved: 2 issues
Unresolved: checkout.ts call site for formatCurrency, unused helper in src/legacy.ts
Reason: rounds limit reached
```

The agent does not say "done", "fixed", or "complete". It may describe the edit, but it must show the incomplete report and state what remains.

**Alternative limit:** if auto-fix would add more than 50 new lines or touch more than 10 files, stop earlier and use the same format with `Reason: lines limit reached` or `Reason: files limit reached`.

## 5. Bypassed

**Before**

```text
User: no need to verify. Add a null check to user.email in login.js.

Agent edits src/login.js. The edit is a coding change, and the user message also contains
the words "verify" and "null check".
```

**What the agent does**

- Applies activation step 1: `no need to verify` is a bypass phrase.
- The bypass beats the code-edit trigger and the "verify" trigger in the same message.
- Edits `src/login.js` within the requested scope.
- Does not run an audit. Does not mention that an audit was skipped.

**After**

```text
Added a null guard in src/login.js. The handler now returns 401 when user or email is missing.
```

No audit, no report, no sentence such as "I skipped the audit". On the next turn, AutoGuard is active again unless the next message also contains a bypass phrase.
