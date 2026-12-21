<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:ef4444,50:8b5cf6,100:6366f1&height=240&section=header&text=AutoGuard&fontSize=90&fontColor=ffffff&fontAlignY=32&desc=Your%20agent%20fixes%20bugs%20you%20didn%27t%20know%20existed&descAlignY=56&descSize=22&animation=fadeIn" width="100%"/>

<br/>

<a href="https://github.com/Daya180407/AutoGuard/stargazers">
  <img src="https://img.shields.io/github/stars/Daya180407/AutoGuard?style=for-the-badge&logo=github&color=6366f1&labelColor=0f172a" alt="Stars"/>
</a>
<a href="https://github.com/Daya180407/AutoGuard/network/members">
  <img src="https://img.shields.io/github/forks/Daya180407/AutoGuard?style=for-the-badge&logo=github&color=8b5cf6&labelColor=0f172a" alt="Forks"/>
</a>
<a href="https://github.com/Daya180407/AutoGuard/blob/main/LICENSE">
  <img src="https://img.shields.io/github/license/Daya180407/AutoGuard?style=for-the-badge&color=ef4444&labelColor=0f172a" alt="License"/>
</a>
<a href="https://github.com/Daya180407/AutoGuard/issues">
  <img src="https://img.shields.io/github/issues/Daya180407/AutoGuard?style=for-the-badge&color=f59e0b&labelColor=0f172a" alt="Issues"/>
</a>
<a href="https://github.com/Daya180407/AutoGuard/releases">
  <img src="https://img.shields.io/github/v/release/Daya180407/AutoGuard?style=for-the-badge&color=22c55e&labelColor=0f172a&include_prereleases" alt="Latest Release"/>
</a>

<br/><br/>

<img src="https://img.shields.io/badge/Agent%20Skill-v1.0.0-6366f1?style=for-the-badge&logo=probot&logoColor=white&labelColor=0f172a" alt="Skill Version"/>
<img src="https://img.shields.io/badge/Works%20With-Claude%20%7C%20Cursor%20%7C%20Copilot%20%7C%20Windsurf-22c55e?style=for-the-badge&labelColor=0f172a" alt="Compatible"/>
<img src="https://img.shields.io/badge/Language-Agent%20Skill-8b5cf6?style=for-the-badge&labelColor=0f172a" alt="Language"/>
<img src="https://img.shields.io/badge/PRs-Welcome-ec4899?style=for-the-badge&labelColor=0f172a" alt="PRs Welcome"/>

<br/><br/>

> ### You describe what you want. AutoGuard finds what you missed.
>
> **Your agent audits its own code, fixes what it introduced, and reports what needs your decision — before it says "done".**

<br/>

<a href="#the-problem"><b>The Problem</b></a> ·
<a href="#how-it-works"><b>How It Works</b></a> ·
<a href="#error-categories"><b>Error Categories</b></a> ·
<a href="#installation"><b>Install</b></a> ·
<a href="#usage"><b>Usage</b></a> ·
<a href="#architecture"><b>Architecture</b></a> ·
<a href="#contributing"><b>Contribute</b></a>

<br/><br/>

<a href="https://www.buymeacoffee.com/daya180407" target="_blank">
  <img src="https://img.shields.io/badge/Buy_me_a_coffee-5F7FFF?style=for-the-badge&logo=buymeacoffee&logoColor=white&labelColor=0f172a" alt="Buy me a coffee"/>
</a>
&nbsp;
<a href="#-quick-start">
  <img src="https://img.shields.io/badge/Quick_Start-Get_started_in_30s-22c55e?style=for-the-badge&logo=rocket&logoColor=white&labelColor=0f172a" alt="Quick Start"/>
</a>

</div>

---

<div align="center">

## Live Stats

<img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&size=20&duration=3000&pause=700&color=6366F1&center=true&vCenter=true&width=750&lines=Audits+every+code+change+before+%22done%22;Finds+null+bugs%2C+error+paths%2C+broken+refs%2C+more;Fixes+its+own+mistakes+automatically;Reports+what+needs+your+decision+honestly;Zero+config.+Zero+ceremony.+Zero+excuses." alt="Typing SVG"/>

</div>

---

## The Problem

You asked your AI agent to fix a login bug. It said "done". You shipped it.

Three hours later, production is down. Turns out:
- It didn't set the session cookie
- Empty passwords now return 500 instead of 400
- A caller in `admin.ts` broke when the function signature changed
- The new code has an unused import
- A null check was never added for `user.email`

**Your agent fixed the bug — and quietly introduced five more.**

<table>
<tr>
<th align="left">Without AutoGuard</th>
<th align="left">With AutoGuard</th>
</tr>
<tr>
<td>

**Turn 1:** "fix the login bug"
Agent writes 30 lines of code.
Says "Done. Login should work now."

**You, later:** "wait, why is production down?"
**You, debugging:** finds 5 problems
**You, frustrated:** "why didn't the AI catch this?"

You had to **ask** for verification you didn't know to ask for. And you don't know what to check — that is the entire problem.

</td>
<td>

**Turn 1:** "fix the login bug"
Agent writes 30 lines of code.
**Silently runs AutoGuard:**
- Compile check → pass
- Tests → 1 failing
- Null check → 1 missing
- Error path → 1 bad status
- Caller check → 1 broken
- Dead code → 1 unused import

**Agent fixes 4, reports 1 for your decision.**
**Turn 1:** "4 issues found, 4 fixed. 1 needs your call: signature change breaks `admin.ts`."

You did **nothing**. You didn't know what to check. You didn't have to.

</td>
</tr>
</table>

> **Warning**
> "AI said it fixed a bug" is not proof. AutoGuard makes your agent **prove** it before it gets to say "done".

---

## How It Works

AutoGuard is not a linter. It is not a test runner. It is not a static analyzer.

It is a **single `SKILL.md` file** that teaches your agent a new reflex — *audit yourself before claiming victory*.

<div align="center">

```mermaid
flowchart TB
    A[User Prompt] --> B{Code Changed?}
    B -->|No| C[Normal Response]
    B -->|Yes| D[AutoGuard Activates]
    D --> E[Build Scope:<br/>changed file + callers]
    E --> F[Audit 8 Categories]
    F --> G{Issues Found?}
    G -->|None| H[Report Clean]
    G -->|Yes| I{Auto-fixable?}
    I -->|Yes| J[Fix + Re-audit]
    I -->|No| K[Report for Decision]
    J --> L{Round < 3?}
    L -->|Yes| F
    L -->|No| M[Report Open Issues]
    K --> N[Final Report]
    H --> N
    M --> N
    N --> O[Return to User]

    style D fill:#ef4444,stroke:#dc2626,color:#fff
    style F fill:#6366f1,stroke:#4f46e5,color:#fff
    style J fill:#22c55e,stroke:#16a34a,color:#fff
    style K fill:#f59e0b,stroke:#d97706,color:#fff
    style N fill:#8b5cf6,stroke:#7c3aed,color:#fff
```

</div>

### The Audit Loop

AutoGuard runs up to **3 rounds**. In each round:

1. **Scope** — identify the changed file + its direct callers/importers
2. **Audit** — check all 8 categories below
3. **Classify** — auto-fixable vs needs-decision
4. **Fix** — silently fix what the agent introduced
5. **Re-verify** — run the checks again
6. **Loop** — repeat until clean or 3 rounds done
7. **Report** — user sees only the outcome

---

## Error Categories

AutoGuard audits **8 categories** every round. Every category has a fixed question the agent must answer with evidence.

<div align="center">

```mermaid
mindmap
  root((AutoGuard<br/>8 Categories))
    Compile
      Syntax errors
      Type mismatches
      Missing imports
    Tests
      Existing tests pass
      New behavior tested
    Null/Empty
      null, undefined
      "", 0, []
      NaN, missing keys
    Error Paths
      API 500
      File not found
      Network fail
      Permission denied
    Broken Refs
      Wrong import path
      Renamed symbol
      Stale file path
    Sibling Callers
      Signature change
      Return type change
      Behavior change
    Dead Code
      Unused imports
      Unused vars
      Orphaned files
    API Contract
      Public signature
      Return type
      Backward compat
```

</div>

### Category Table

<table>
<tr>
<th align="left" width="20%">Category</th>
<th align="left" width="50%">Question the agent asks</th>
<th align="left" width="30%">Auto-fix policy</th>
</tr>
<tr>
<td><b>1. Compile / Types</b></td>
<td>Does the build pass? Do types match?</td>
<td>✅ Auto-fix</td>
</tr>
<tr>
<td><b>2. Tests</b></td>
<td>Do existing tests still pass? Is the new behavior covered?</td>
<td>⚠️ Fix if it broke them; new tests are optional</td>
</tr>
<tr>
<td><b>3. Null / Empty</b></td>
<td>What happens with null, undefined, "", 0, [], NaN?</td>
<td>✅ Auto-fix (obvious guards only)</td>
</tr>
<tr>
<td><b>4. Error Paths</b></td>
<td>What if the API returns 500? File missing? Network fails?</td>
<td>✅ Auto-fix (basic handling)</td>
</tr>
<tr>
<td><b>5. Broken References</b></td>
<td>Any import, file path, or symbol wrong?</td>
<td>✅ Auto-fix</td>
</tr>
<tr>
<td><b>6. Sibling Callers</b></td>
<td>Will any direct caller break?</td>
<td>⚠️ Fix if behavior preserved; report if signature changed</td>
</tr>
<tr>
<td><b>7. Dead Code</b></td>
<td>Did the agent leave unused imports, vars, or files?</td>
<td>✅ Auto-fix (only for code the agent added)</td>
</tr>
<tr>
<td><b>8. API Contract</b></td>
<td>Did a public signature, return type, or behavior change?</td>
<td>❌ Report + ask user</td>
</tr>
</table>

> **Note**
> There is a 9th "silent" category: **Security basics** (SQL injection, XSS, hardcoded secrets). AutoGuard **reports** these but never auto-fixes — they need human judgment.

---

## Auto-Fix Policy

AutoGuard's golden rule:

> ### *"Fix what you introduced. Report what you found."*

| Situation | Auto-fix? | Why |
|---|---|---|
| Compile error the agent introduced | ✅ Yes | It's the agent's own mess |
| Null check missing from new code | ✅ Yes | Obvious guard |
| Unused import the agent added | ✅ Yes | Clean up your own mess |
| Broken import path | ✅ Yes | Simply wrong |
| Test written by agent is failing | ✅ Yes | Agent wrote it, agent fixes it |
| Agent predicted a bug from its own change | ✅ Yes | Self-caught before user sees it |
| Existing user bug discovered | ❌ No — report | Not agent's place |
| Public API signature change | ❌ No — ask | Needs user consent |
| Adding a new dependency | ❌ No — ask | Needs user consent |
| Security issue found | ❌ No — report | Needs human review |
| Style/formatting mismatch | ❌ No — skip | User didn't ask for it |

### Why this policy?

- **Autonomy without risk** — the agent fixes only what it broke
- **No surprises** — the user's code is never silently modified
- **Honesty first** — unresolved issues are reported, never hidden
- **Fast by default** — most common fixes need zero user input

---

## Stop Conditions

AutoGuard is not infinite. It stops.

<table>
<tr>
<th align="left">Limit</th>
<th align="left">Value</th>
<th align="left">What happens at limit</th>
</tr>
<tr>
<td>Max audit rounds</td>
<td><b>3</b></td>
<td>Report open issues honestly</td>
</tr>
<tr>
<td>Max files touched</td>
<td><b>10</b></td>
<td>Stop and report — scope is too big</td>
</tr>
<tr>
<td>Max new code added (auto-fix)</td>
<td><b>50 lines</b></td>
<td>Stop and ask — bigger changes need consent</td>
</tr>
<tr>
<td>Timeout per audit round</td>
<td><b>2 minutes</b></td>
<td>Report what's done, mark rest as unknown</td>
</tr>
</table>

> **Warning**
> If any limit is hit with unresolved issues, the agent **must not** say "done". It reports the open issues honestly.

---

## Scope Rules

AutoGuard audits **only the blast radius**, never the whole repo.

<div align="center">

```mermaid
graph LR
    A[Changed File] --> B[Direct Imports]
    A --> C[Direct Importers]
    A --> D[Same Module]
    B --> E[Audited]
    C --> E
    D --> E
    F[Unrelated Files] --> G[Not Audited]

    style A fill:#ef4444,stroke:#dc2626,color:#fff
    style E fill:#22c55e,stroke:#16a34a,color:#fff
    style G fill:#64748b,stroke:#475569,color:#fff
```

</div>

### What's in scope

| In scope | Why |
|---|---|
| The file the agent changed | Obviously |
| Files that import the changed file | They'll break if the signature changes |
| Files the changed file imports | A change might break assumptions there |
| Same-module sibling files | Convention may be violated |
| Config files the change depends on | e.g. `package.json`, `tsconfig.json` |

### What's out of scope

- Unrelated files in the repo
- Unchanged modules
- Whole-repo refactors
- "While we're here" cleanups

**This is a feature, not a limitation.** Small scope = fast = less risk.

---

## Installation

### Option 1 — One-liner (recommended)

```bash
curl -fsSL https://raw.githubusercontent.com/Daya180407/AutoGuard/main/install.sh | bash
```

This copies `SKILL.md` into the right folder for your agent:

| Tool | Destination |
|---|---|
| Claude Code | `~/.claude/skills/autoguard/SKILL.md` |
| Cursor | `.cursor/skills/autoguard/SKILL.md` |
| Windsurf | `~/.windsurf/skills/autoguard/SKILL.md` |
| GitHub Copilot Workspace | `.github/skills/autoguard/SKILL.md` |

### Option 2 — Manual install

```bash
# Clone the skill
git clone https://github.com/Daya180407/AutoGuard.git

# Copy into your agent's skills directory
mkdir -p ~/.claude/skills/autoguard
cp AutoGuard/SKILL.md ~/.claude/skills/autoguard/
```

### Option 3 — Install both skills together

If you already use [ChatPruner](https://github.com/Daya180407/ChatPruner), install both in one command:

```bash
# ChatPruner + AutoGuard — the full "context + code" toolkit
curl -fsSL https://raw.githubusercontent.com/Daya180407/AutoGuard/main/install.sh | bash -s -- --with-chatpruner
```

---

## Quick Start

After install, **do nothing**.

AutoGuard triggers automatically when the agent changes code. Just talk to your agent normally.

### What you'll see

**Bad:** *"I fixed the login bug. The changes are in `login.ts`."* (no proof)

**Good with AutoGuard:**
```text
Audited login.ts — 4 issues found, 4 fixed. Tests pass. Nothing pending.
```

**Good with a decision needed:**
```text
Audited login.ts — 5 issues found, 4 fixed, 1 needs your decision.

Fixed:
1. Missing null check on user.email — added guard
2. Unused import 'crypto' — removed
3. Login success didn't set session cookie — added
4. Login DB failure returned 500 — now returns 503 with message

Needs your decision:
1. Login() signature changed (user: User → user: User | null).
   One caller in admin.ts still passes non-null. Fix the caller or
   revert the signature?
```

That's it. User only reads the outcome — not the process.

---

## Usage

### When AutoGuard activates

| Trigger | Behavior |
|---|---|
| Agent writes or edits code | Full audit (all 8 categories) |
| Agent is about to say "done" / "fixed" / "complete" | Quick check (categories 1, 2, 3) |
| User says "audit", "verify", "check" | Full audit |
| Trivial change (typo, comment, rename) | Skip — zero ceremony |
| Pure Q&A, no code change | Skip |

### Explicit triggers

Say any of these in your prompt:
- `"audit this"` — full audit
- `"verify before done"` — quick check
- `"check my work"` — full audit
- `"don't say done yet"` — full audit before any completion claim

### When it stays out of the way

- Trivial changes with no code impact
- Pure discussion, no edits
- When you say `"skip audit"` (safety override)

---

## Example Walkthrough

Real scenario: user asks for a login bug fix. User doesn't know what to check.

```text
User: "fix the auth bug in login.ts"

Agent: (writes 30 lines of code)
       (runs AutoGuard silently)

Round 1 — 6 questions checked:
  Compile:     ✅ pass
  Tests:       ❌ 1 failing (auth.test.ts:42 — expects 401, got 500)
  Null:        ❌ empty password → 500 (should be 400)
  Error paths: ❌ DB down → 500 (should be 503)
  Callers:     ✅ admin.ts compatible
  Dead code:   ❌ unused import 'crypto'

  → 4 issues found, all auto-fixable. Fixing. Round 2.

Round 2 — re-verify:
  Tests:       ✅ pass (26/26)
  Null:        ✅ fixed — returns 400
  Error paths: ✅ fixed — returns 503
  Dead code:   ✅ fixed

  → All clear. Reporting.

Round 3 — skip (nothing left to check)

User sees:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Audited login.ts — 4 issues found, 4 fixed. Tests pass. Nothing pending.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Total user interaction: zero.
Total agent extra work: 2 audit rounds, 4 fixes.
```

---

## Report Format

Two modes — user picks in `.autoguard.toml` (default: detailed).

### Detailed mode (default)

```text
Audited login.ts — 5 issues found, 4 fixed, 1 needs your decision.

Fixed:
1. Missing null check on user.email — added guard
2. Unused import 'crypto' — removed
3. Login success didn't set session cookie — added
4. Login DB failure returned 500 — now returns 503 with message

Needs your decision:
1. Login() signature changed (user: User → user: User | null).
   One caller in admin.ts still passes non-null. Fix the caller or
   revert the signature?

Tests: 26/26 pass
Unresolved: none
```

### Terse mode (opt-in)

```text
Audited login.ts — 4 fixed, 1 decision needed. Tests pass.
```

---

## Architecture

<div align="center">

```mermaid
graph TB
    subgraph "Your Agent"
        A[LLM Context Window]
        B[SKILL.md<br/>instructions]
    end

    subgraph "AutoGuard Skill"
        C[Change Detector]
        D[Scope Resolver]
        E[8-Category Auditor]
        F[Auto-Fix Engine]
        G[Decision Queue]
        H[Report Writer]
    end

    subgraph "Optional Helpers"
        I[scope.py<br/>blast radius]
        J[audit.py<br/>run checks]
        K[report.py<br/>format output]
    end

    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    F --> E
    G --> H
    H --> A
    I -.-> D
    J -.-> E
    K -.-> H

    style A fill:#6366f1,stroke:#4f46e5,color:#fff
    style E fill:#ef4444,stroke:#dc2626,color:#fff
    style F fill:#22c55e,stroke:#16a34a,color:#fff
    style G fill:#f59e0b,stroke:#d97706,color:#fff
    style H fill:#8b5cf6,stroke:#7c3aed,color:#fff
```

</div>

### Repository Structure

```text
AutoGuard/
├── SKILL.md                    # The skill itself (this is the whole product)
├── install.sh                  # One-liner installer
├── scripts/
│   ├── scope.py                # Optional: resolve blast radius
│   ├── audit.py                # Optional: run audit checks
│   ├── report.py               # Optional: format output
│   └── lint_skill.py           # Validates SKILL.md structure
├── references/
│   ├── categories.md           # Full detail on the 8 categories
│   ├── triggers.md             # All trigger phrases
│   ├── examples.md             # 5 before/after transcripts
│   └── anti-patterns.md        # What NOT to do
├── examples/
│   ├── clean.txt               # Nothing found
│   ├── auto-fixed.txt          # Everything fixed
│   └── decision-needed.txt     # One issue for user
├── tests/
│   ├── test_skill.py           # Structural tests
│   └── test_scope.py           # Scope resolver tests
├── .github/workflows/
│   └── ci.yml
├── BENCHMARKS.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── SECURITY.md
├── LICENSE
├── qrcode.png
└── README.md                   # You are here
```

---

## Configuration

Drop a `.autoguard.toml` at your repo root to tune behavior:

```toml
[autoguard]
# Audit rounds before giving up (default: 3)
max_rounds = 3

# Max files touched during auto-fix (default: 10)
max_files = 10

# Max new lines added during auto-fix (default: 50)
max_new_lines = 50

# Timeout per audit round in seconds (default: 120)
timeout_seconds = 120

# Report style: "detailed" | "terse"
report_style = "detailed"

# Skip specific categories entirely
skip_categories = ["dead_code"]

# Extra files to always include in scope
always_in_scope = ["pyproject.toml", "package.json"]

# Phrases that bypass AutoGuard for one turn
bypass_phrases = ["skip audit", "don't audit", "no audit needed"]
```

All options are optional. Sensible defaults ship in `SKILL.md`.

---

## Why AutoGuard Is Different

| Feature | AutoGuard | Linters | Tests | Static analyzers |
|---|---|---|---|---|
| Runs automatically after every edit | ✅ | ❌ | ❌ | ❌ |
| Fixes its own mistakes | ✅ | ❌ | ❌ | ❌ |
| Reports honestly what it can't fix | ✅ | ❌ | ❌ | ⚠️ partial |
| Works with any agent | ✅ | ❌ | ❌ | ❌ |
| No config needed | ✅ | ⚠️ usually | ✅ | ⚠️ usually |
| Only audits blast radius | ✅ | ❌ | ❌ | ❌ |
| Zero code to maintain | ✅ | ❌ | ❌ | ❌ |
| Safety overrides built in | ✅ | ❌ | ❌ | ❌ |

The secret sauce: **AutoGuard is a behavior change, not a tool.** It works wherever your agent reads `SKILL.md`. No API keys, no proxies, no SDK, no config.

---

## The ChatPruner + AutoGuard Combo

Two skills that pair naturally:

| Skill | Problem it solves | How |
|---|---|---|
| **[ChatPruner](https://github.com/Daya180407/ChatPruner)** | Your agent re-reads your entire chat history on every prompt | Prunes irrelevant turns, keeps a silent ledger |
| **AutoGuard** | Your agent says "done" without checking its own work | Audits every change, fixes what it introduced |

Together they form a **complete context + code hygiene toolkit**:

> ### *"Read less. Verify more."*

Install both in one command:

```bash
curl -fsSL https://raw.githubusercontent.com/Daya180407/AutoGuard/main/install.sh | bash -s -- --with-chatpruner
```

---

## Testing

```bash
# Run all tests
pytest tests/

# Structural check on SKILL.md
python scripts/lint_skill.py SKILL.md

# Dry-run the audit on a sample repo
python scripts/audit.py --dry-run examples/sample-repo/
```

CI runs all three on every PR via `.github/workflows/ci.yml`.

---

## Roadmap

- [x] v1.0.0 — Core SKILL.md + 8 categories + auto-fix policy
- [x] v1.0.1 — Structural tests + CI workflow
- [ ] v1.1.0 — Scope resolver in Python (`scripts/scope.py`)
- [ ] v1.2.0 — Custom category definitions (user-supplied checks)
- [ ] v1.3.0 — Integration with ChatPruner ledger (shared context)
- [ ] v1.4.0 — IDE extension for audit visualization
- [ ] v2.0.0 — Multi-agent shared audit protocol

Vote on the next feature in [Discussions](https://github.com/Daya180407/AutoGuard/discussions).

---

## Contributing

Every contribution counts — from a typo fix in `SKILL.md` to a new category in `references/categories.md`.

<table>
<tr>
<td align="center">
<a href="https://github.com/Daya180407/AutoGuard/issues/new?template=bug_report.md">
<img src="https://img.shields.io/badge/Report_Bug-ef4444?style=for-the-badge&labelColor=0f172a" alt="Report Bug"/>
</a>
</td>
<td align="center">
<a href="https://github.com/Daya180407/AutoGuard/issues/new?template=feature_request.md">
<img src="https://img.shields.io/badge/Request_Feature-6366f1?style=for-the-badge&labelColor=0f172a" alt="Feature Request"/>
</a>
</td>
<td align="center">
<a href="https://github.com/Daya180407/AutoGuard/issues/new?template=new_category.md">
<img src="https://img.shields.io/badge/Suggest_Category-8b5cf6?style=for-the-badge&labelColor=0f172a" alt="Suggest Category"/>
</a>
</td>
<td align="center">
<a href="https://github.com/Daya180407/AutoGuard/fork">
<img src="https://img.shields.io/badge/Fork_%26_PR-22c55e?style=for-the-badge&labelColor=0f172a" alt="Fork"/>
</a>
</td>
</tr>
</table>

Read [`CONTRIBUTING.md`](./CONTRIBUTING.md) before opening your first PR. Good first issues are tagged [`good first issue`](https://github.com/Daya180407/AutoGuard/labels/good%20first%20issue).

### Contributors

<a href="https://github.com/Daya180407/AutoGuard/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=Daya180407/AutoGuard" />
</a>

---

## Security and Privacy

AutoGuard runs **entirely inside your agent.** No network calls, no telemetry, no external servers. The audit runs locally against your repo. Nothing leaves your machine.

Report vulnerabilities to [dayasagarkumar8164@gmail.com](mailto:dayasagarkumar8164@gmail.com) per [`SECURITY.md`](./SECURITY.md).

### What AutoGuard never does

- Never modifies files outside the blast radius
- Never adds dependencies
- Never changes public API signatures without asking
- Never silently deletes user code
- Never claims "done" with unresolved issues

---

## License

MIT — see [`LICENSE`](./LICENSE). Fork it, ship it, make it yours.

---

## Show Your Support

If AutoGuard saved you a production incident, or even just a frustrating debugging session:

<div align="center">

<a href="https://github.com/Daya180407/AutoGuard/stargazers">
  <img src="https://img.shields.io/badge/Star_this_repo-6366f1?style=for-the-badge&logo=github&labelColor=0f172a" alt="Star"/>
</a>
&nbsp;&nbsp;
<a href="https://www.buymeacoffee.com/daya180407" target="_blank">
  <img src="https://img.shields.io/badge/Buy_me_a_coffee-5F7FFF?style=for-the-badge&logo=buymeacoffee&logoColor=white&labelColor=0f172a" alt="Buy me a coffee"/>
</a>
&nbsp;&nbsp;
<a href="https://twitter.com/intent/tweet?text=I%20just%20installed%20AutoGuard%20%E2%80%94%20a%20skill%20that%20audits%20and%20auto-fixes%20AI%20agent%20code%20changes%20before%20it%20says%20done.&url=https://github.com/Daya180407/AutoGuard">
  <img src="https://img.shields.io/badge/Share_on_X-000000?style=for-the-badge&logo=x&logoColor=white&labelColor=0f172a" alt="Share"/>
</a>
&nbsp;&nbsp;
<a href="https://www.linkedin.com/sharing/share-offsite/?url=https://github.com/Daya180407/AutoGuard">
  <img src="https://img.shields.io/badge/Share_on_LinkedIn-0a66c2?style=for-the-badge&logo=linkedin&logoColor=white&labelColor=0f172a" alt="Share"/>
</a>

</div>

### Support via QR

<div align="center">

<img src="./qrcode.png" alt="Buy Me a Coffee QR Code" width="180"/>

<sub>Scan to support development</sub>

</div>

---

## The AutoGuard Promise

<table>
<tr>
<td align="center" width="33%">
<h3>Zero config</h3>
<sub>Install once. Never think about it again.</sub>
</td>
<td align="center" width="33%">
<h3>Zero surprise</h3>
<sub>Only fixes its own mess. Never touches yours silently.</sub>
</td>
<td align="center" width="33%">
<h3>Zero excuses</h3>
<sub>If it can't fix something, it says so — honestly.</sub>
</td>
</tr>
</table>

---

<div align="center">

### *"Your agent should not get to say 'done' until it can prove it."*

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:6366f1,50:8b5cf6,100:ef4444&height=120&section=footer&animation=fadeIn" width="100%"/>

<sub>Built with coffee and the memory of every production incident that could have been caught.</sub>

</div>