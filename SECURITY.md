# Security Policy

## Supported Versions

| Version | Supported |
|---|---|
| 1.0.x | Yes |

## Report a Vulnerability Privately

Do not open a public issue for a security problem.

Send the report by email to [dayasagarkumar8164@gmail.com](mailto:dayasagarkumar8164@gmail.com) with the subject `AutoGuard security report`.

Include:

- The affected version and file or script.
- Steps to reproduce the problem.
- The expected behavior and the actual behavior.
- Any proof of concept or sample input.
- The impact you expect, such as a safety rule bypass, command injection, path traversal, or secret exposure.

Do not include real credentials, tokens, or private data. Use redacted examples.

## In Scope

Security reports for this repository include:

- A way to make an agent bypass the hard safety rules in `SKILL.md`, including edits outside the blast radius, silent public API changes, hidden security findings, or false completion claims.
- A way to make a bypass phrase persist across turns or suppress the required report when issues were found.
- Command injection or argument injection in `install.sh`.
- Path traversal or writes outside the intended target in `install.sh` or helper scripts.
- A flaw in `scripts/scope.py`, `scripts/audit.py`, `scripts/report.py`, or `scripts/lint_skill.py` that reads or writes outside the repository or executes unintended code.
- A false PASS from a helper script where the check could not gather evidence.

## Out of Scope

These are not vulnerabilities in AutoGuard:

- Bugs in the AI agent or IDE that runs the skill.
- A user explicitly editing files or code outside the skill.
- Style, lint, or formatting preferences.
- Reports that need access to a private repository or private data without a reproducible example.
- General feature requests. Open a normal issue for those.

## Handling

Reports are reviewed privately. If the report is accepted, the fix and disclosure are coordinated with the reporter. Please give time for a fix before public disclosure.

## Safe Use

AutoGuard is a set of instructions and helper scripts, not a sandbox or a security scanner. It does not replace code review, tests, type checking, or a dedicated security review. Keep secrets out of source files and use your project's secret manager.
