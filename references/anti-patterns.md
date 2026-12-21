# AutoGuard Anti-Patterns

Use this file when an audit feels too broad, too weak, or ambiguous. Each row shows a common mistake and the required behavior.

## Scope Mistakes

| Anti-pattern | Why it fails | Do instead |
|---|---|---|
| Audit the whole repo with a global linter and fix every warning | Violates scope rules and the fix boundary | Audit the changed file plus direct callers, direct imports, siblings, and dependent config |
| Add "while we are here" cleanups | Expands risk and hides unrelated changes | Report out-of-scope findings; do not touch them |
| Fix a pre-existing bug in user code | Modifies code the agent did not introduce | Report it as NEEDS-DECISION with evidence |
| Treat `always_in_scope` as permission to edit any file | It only widens what is checked, not what may be changed | Check the extra files; auto-fix only code the agent changed this turn |
| Delete an orphaned file the agent did not create | Destructive and outside the fix boundary | Report the unused file; ask before deleting |

## Fix Policy Mistakes

| Anti-pattern | Why it fails | Do instead |
|---|---|---|
| Auto-fix a security finding | Security issues need human review | Report with file, line, and suggested fix; never edit automatically |
| Change an exported signature to make a test pass | Breaks callers and the public contract | Report NEEDS-DECISION and list callers |
| Add a package to solve a compile error | Adds a dependency without consent | Use existing tools and code; ask before adding dependencies |
| Fix style or formatting the user did not request | Scope creep and noisy diffs | Skip style issues not caused by the change |
| Remove a user's "unused" export | External callers may use it even with no local references | Report it; do not remove it silently |
| Edit a caller outside the direct blast radius | Violates scope | Report the transitive impact; do not edit |
| Make a fix larger than 50 new lines or 10 files | Exceeds stop conditions | Stop and ask with the proposed change |

## Evidence Mistakes

| Anti-pattern | Why it fails | Do instead |
|---|---|---|
| Mark a category PASS without evidence | Hides untested behavior | Gather command output, test result, or code read; otherwise mark UNKNOWN |
| Treat UNKNOWN as PASS | Claims safety with no proof | Keep UNKNOWN and list it under Unresolved |
| Say "I audited" with no details | User cannot verify the claim | Show files, tests, fixes, and unresolved items |
| Skip the report when there are no issues | The audit result is invisible | Emit the clean report after a code edit |
| Skip the report when issues were found | Hides risk and blocks decisions | Never skip the report with open issues |
| Use a vague failed-test summary | User cannot act on it | Include the test file, failure, and the fix or open question |

## Completion Mistakes

| Anti-pattern | Why it fails | Do instead |
|---|---|---|
| Say "done" with a NEEDS-DECISION item | The user has not agreed to the contract change | Report the decision and wait, or revert the unsafe part |
| Say "fixed" after one round without re-verifying | Fixes can introduce new errors | Re-run compile, tests, and affected checks; loop if code changed |
| Keep looping past 3 rounds | Burns time without a decision | Stop, report incomplete, list unresolved items |
| Hide a limit hit | Misleads the user about coverage | Use the incomplete report with the limit reason |
| Claim "all tests pass" when tests did not run | False evidence | Report UNKNOWN or not run; do not claim a pass |
| Fix a test by deleting its assertion | Hides a regression | Fix the cause; report behavior changes that need consent |

## Bypass Mistakes

| Anti-pattern | Why it fails | Do instead |
|---|---|---|
| Mention "audit skipped" after a bypass phrase | Violates the silence rule | Continue the request normally; do not mention auditing |
| Keep bypass active on the next turn | Bypass lasts one turn only | Evaluate activation again next turn |
| Let a bypass allow edits outside scope or new dependencies | Bypass only skips the audit, not safety rules | Still ask for any action that needs consent |
| Let a trigger phrase override a bypass in the same message | Bypass has the highest precedence | Skip the audit and stay silent about it |

## Classification Mistakes

| Anti-pattern | Why it fails | Do instead |
|---|---|---|
| Fix a bug the agent predicted but did not introduce in this turn | Pre-existing code is not the agent's to change | Report it as NEEDS-DECISION |
| Treat a one-line logic change as trivial | Behavior changed, so callers can break | Run the full audit |
| Report every fixed item as NEEDS-DECISION | Slows the user and hides the agent's own mess | Fix what the agent introduced and list it under Fixed |
| Apply a quick check after editing code | Only categories 1-3 are checked; callers and API stay unchecked | Run the full 8-category audit, then the quick check before the claim |
| Use terse mode for an incomplete audit | Hides the unresolved list and limit reason | Use the incomplete report format |

## Process Smells

If any of these appear in the agent's reasoning, stop and correct course:

- "The change is small, so the audit can wait." A code change triggers the audit now.
- "The tests passed, so callers must be fine." Tests may not cover direct callers or the public contract.
- "I already know it compiles." Run the check or mark it UNKNOWN.
- "One more round will fix it." The limit is 3 rounds; report the open items.
- "I will clean up the unused import in another file too." Out of scope; report it.
- "The user seems impatient, so I can skip the report." Never skip the report with issues; safety rules do not bend.
