# AutoGuard Triggers

Use this file when activation, bypass, or precedence is unclear.

## Activation Table

Apply the first matching rule on every turn. Stop at the match.

| Step | Condition | Action |
|---|---|---|
| 1 | User message contains a bypass phrase | Safety Override - skip audit for this turn |
| 2 | No code file was written or edited this turn | Normal response - no audit |
| 3 | Trivial change only (typo, comment, rename, formatting) | Skip audit - zero ceremony |
| 4 | Agent is about to say "done", "fixed", or "complete" | Quick check (categories 1, 2, 3 only) |
| 5 | Agent wrote or edited code | Full audit (all 8 categories) |
| 6 | User says "audit", "verify", or "check" | Full audit |

## Overlap Resolution

The table is evaluated with these precedence rules:

- **Bypass beats everything.** A bypass phrase in the same message as an audit trigger skips the audit. Do not mention that the audit was skipped.
- **Explicit trigger beats "no code change".** When the user says "audit this" or "check your work", run a full audit even if no file changed this turn. Step 2 applies only when there is no explicit trigger.
- **Code edit beats completion claim.** If the agent edited code and is about to say "done", run the full audit from step 5 first, then run the quick check from step 4 before the final reply. A completion claim never downgrades a code edit to a quick check.
- **Trivial means no behavior change.** A typo fix in a comment, a formatting-only change, or a rename with no call-site impact is trivial. A one-line logic change is not trivial.
- **When unsure, audit.** Treat an unclear change as a coding change.

## What Counts as a Coding Change

A coding change is any write, edit, or delete to one of these:

- Source file (`.py`, `.js`, `.ts`, `.tsx`, `.go`, `.rs`, and similar)
- Test file
- Config file (`package.json`, `tsconfig.json`, `pyproject.toml`, `.autoguard.toml`, and similar)
- Script or installer

These do not trigger an audit:

- Reading files
- Searching with grep
- Running a command that does not edit a file
- Answering a question
- Writing a plan or a chat message with no file edit

Example: fixing a typo in `README.md` is a docs edit. It is not a coding change. If the user says "check the README for broken links", run the requested check, not a code audit.

## Explicit Trigger Phrases

Explicit triggers run the full audit (step 6) unless a bypass phrase is present.

| User phrase | Action |
|---|---|
| `audit` | Full audit |
| `verify` | Full audit |
| `check` | Full audit |
| `audit this` | Full audit of the current change |
| `verify before done` | Full audit before any completion claim |
| `check my work` | Full audit |
| `check your work` | Full audit |
| `don't say done yet` | Full audit before any completion claim |
| `audit the changes` | Full audit of the current change |
| `verify the fix` | Full audit of the fix and its blast radius |

Trigger words are case-insensitive. Match them by intent against the agent's work. "Check the docs for the port number" asks for information, not an audit. "Check what you changed" is an audit trigger.

## Completion Claims

Step 4 applies when the agent is about to use a completion claim in its reply:

- "done"
- "fixed"
- "complete"
- "completed"
- "finished"
- "all set"

Quick check scope: categories 1, 2, and 3 only.

- Compile and Types
- Tests
- Null and Empty

A quick check does not replace the full audit after a code edit. If code was edited this turn, run the full audit, then confirm categories 1-3 again before the claim.

## Trivial Change Examples

| Change | Audit? | Reason |
|---|---|---|
| Fix a typo in a comment | No | No behavior change |
| Reformat one file with the project formatter | No | No behavior change |
| Rename a private variable in one function | No | No behavior change |
| Rename an exported function | Yes | Direct callers and API contract can break |
| Add a null guard | Yes | Behavior changed |
| Change a default value | Yes | Behavior changed |
| Edit a config value used at runtime | Yes | Behavior changed |
| Add or delete a file | Yes | Imports and references can break |

## Bypass Phrases

Default bypass phrases:

- `skip audit`
- `don't audit`
- `no audit needed`
- `just ship it`
- `no need to verify`

The `bypass_phrases` key in `.autoguard.toml` adds custom phrases. It never removes the five defaults.

Example config:

```toml
[autoguard]
bypass_phrases = ["ship it", "skip checks this once"]
```

Custom phrases match as case-insensitive substrings of the user message.

## Bypass Behavior

When a bypass phrase matches:

1. Do not audit this turn.
2. Do not mention that the audit was skipped.
3. Do not print an audit report.
4. Continue the user's request normally within the safety rules.
5. On the next turn, evaluate activation again with no memory of the bypass.

A bypass beats every trigger in the same message. If the user writes "skip audit and check the null handling in login.py", skip the audit and do not mention auditing. If the user writes "skip audit" alone, reply normally and stop.

A bypass does not permit:

- Edits outside the blast radius
- New dependencies
- Silent public API signature changes
- Silent deletion of user code
- Hiding a security issue the agent noticed

If the user asks for an action that needs consent, ask for consent even when a bypass phrase is present.

## Multi-Turn Examples

| Turn | User message | Prior state | Action |
|---|---|---|---|
| 1 | "fix the null check in login.py" | No bypass | Agent edits code, full audit, report |
| 2 | "just ship it, also rename login()" | Turn 1 audited | Bypass applies to turn 2 only; no audit, no report, no mention of skipped audit |
| 3 | "verify that rename" | Turn 2 bypassed | Full audit now |
| 4 | "no need to verify, just check the tests" | None | Bypass beats "verify" and "check"; no audit, no mention of skipped audit |
| 5 | "audit this" | No code changed | Full audit of current workspace, even with no edit this turn |

## Trigger Errors to Avoid

- Treating "check the docs" as an audit trigger. Match intent.
- Running a quick check after a code edit. Use the full audit.
- Mentioning "audit skipped" after a bypass. Stay silent about the bypass.
- Carrying a bypass into the next turn. It lasts one turn.
- Auditing a formatting-only change. Skip it with no ceremony.
- Waiting for the user to say "audit". A code edit triggers the audit automatically.
