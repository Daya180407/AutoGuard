from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = ROOT / "SKILL.md"

REQUIRED_SECTIONS = [
    "Overview",
    "Activation Order",
    "The Audit Loop",
    "The 8 Categories",
    "Auto-Fix Policy",
    "Stop Conditions",
    "Scope Rules",
    "Report Format",
    "Safety Overrides",
    "Configuration",
    "What AutoGuard Never Does",
    "References",
]

REQUIRED_KEYWORDS = [
    "audit", "verify", "check", "done", "fixed", "complete", "code change", "code edit",
]

CATEGORIES = [
    "Compile and Types",
    "Tests",
    "Null and Empty",
    "Error Paths",
    "Broken References",
    "Sibling Callers",
    "Dead Code",
    "API Contract",
]

NEVER_RULES = [
    "Never modifies files outside the blast radius",
    "Never adds new dependencies",
    "Never changes public API signatures without asking",
    "Never silently deletes user code",
    'Never claims "done" with unresolved issues',
    "Never audits the whole repo by default",
    "Never auto-fixes security issues - always reports them",
    "Never skips the report if any issue was found",
    "Never bypasses safety rules even if the user is impatient",
    'Never says "I audited" without showing what was checked',
]

BYPASS_PHRASES = ["skip audit", "don't audit", "no audit needed", "just ship it", "no need to verify"]

CONFIG_KEYS = [
    "max_rounds", "max_files", "max_new_lines", "timeout_seconds",
    "report_style", "skip_categories", "always_in_scope", "bypass_phrases",
]

GENERATED_FILES = [
    "SKILL.md", "install.sh", "LICENSE", ".gitignore", "CONTRIBUTING.md",
    "SECURITY.md", "CHANGELOG.md", ".github/workflows/ci.yml",
    "scripts/lint_skill.py", "scripts/scope.py", "scripts/audit.py", "scripts/report.py",
    "references/categories.md", "references/triggers.md", "references/examples.md",
    "references/anti-patterns.md", "tests/test_skill.py", "tests/test_scope.py",
]

EMOJI_RE = re.compile(
    "["
    "\U0001f000-\U0001faff"
    "\U00002600-\U000027bf"
    "\U00002b00-\U00002bff"
    "\U0000fe0f"
    "\U0000200d"
    "]"
)


def read_skill() -> str:
    return SKILL_PATH.read_text(encoding="utf-8")


def frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    assert lines[0].strip() == "---"
    end = lines.index("---", 1)
    data = {}
    for line in lines[1:end]:
        if ":" in line:
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip().strip("\"'")
    return data


def headings(text: str) -> list[str]:
    found = []
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence and line.startswith("## "):
            found.append(line[3:].strip())
    return found


def run(args: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, text=True, capture_output=True, **kwargs)


def test_skill_exists_and_is_under_500_lines() -> None:
    assert SKILL_PATH.is_file()
    assert len(read_skill().splitlines()) < 500


def test_frontmatter_has_name_and_trigger_keywords() -> None:
    data = frontmatter(read_skill())
    assert data["name"] == "autoguard"
    description = data["description"].lower()
    for keyword in REQUIRED_KEYWORDS:
        assert keyword in description, f"missing keyword: {keyword}"


def test_required_sections_are_exact_and_in_order() -> None:
    assert headings(read_skill()) == REQUIRED_SECTIONS


def test_all_eight_categories_and_silent_security_are_present() -> None:
    text = read_skill()
    for index, category in enumerate(CATEGORIES, 1):
        assert f"| {index} | {category} |" in text, f"missing category row: {category}"
    assert "Category 9 (silent): Security Basics" in text
    assert "Always report" in text


def test_safety_rules_are_present() -> None:
    text = read_skill()
    for rule in NEVER_RULES:
        assert rule in text, f"missing safety rule: {rule}"


def test_activation_table_rows_are_present() -> None:
    text = read_skill()
    rows = [
        "| 1 | User message contains a bypass phrase |",
        "| 2 | No code file was written or edited this turn |",
        "| 3 | Trivial change only (typo, comment, rename, formatting) |",
        '| 4 | Agent is about to say "done", "fixed", or "complete" |',
        "| 5 | Agent wrote or edited code |",
        '| 6 | User says "audit", "verify", or "check" |',
    ]
    for row in rows:
        assert row in text, f"missing activation row: {row}"
    assert "Quick check (categories 1, 2, 3 only)" in text
    assert "Full audit (all 8 categories)" in text
    assert "Safety Override - skip audit for this turn" in text


def test_bypass_phrases_and_config_keys_are_present() -> None:
    text = read_skill()
    for phrase in BYPASS_PHRASES:
        assert phrase in text, f"missing bypass phrase: {phrase}"
    for key in CONFIG_KEYS:
        assert f"{key} = " in text, f"missing config key: {key}"
    assert 'report_style = "detailed"' in text


def test_report_templates_are_present() -> None:
    text = read_skill()
    assert "Audited <files> - no issues found. Tests pass. Nothing pending." in text
    assert "Audit incomplete after <N> rounds." in text
    assert "Reason: <rounds|files|lines|timeout> limit reached" in text
    assert "Tests: <X>/<Y> pass" in text
    assert "Needs your decision:" in text


def test_no_emojis_or_placeholder_text_in_skill() -> None:
    text = read_skill()
    assert not EMOJI_RE.search(text)
    placeholder_re = re.compile(r"\b(?:TODO|TBD|FIXME|XXX)\b|lorem ipsum|\[insert[^\]]*\]", re.IGNORECASE)
    assert not placeholder_re.search(text)


def test_reference_files_exist_and_are_under_500_lines() -> None:
    for name in ("categories.md", "triggers.md", "examples.md", "anti-patterns.md"):
        path = ROOT / "references" / name
        assert path.is_file(), f"missing reference file: {name}"
        assert len(path.read_text(encoding="utf-8").splitlines()) < 500


def test_scripts_and_installer_are_under_200_lines() -> None:
    targets = [ROOT / "install.sh"] + sorted((ROOT / "scripts").glob("*.py"))
    for path in targets:
        line_count = len(path.read_text(encoding="utf-8").splitlines())
        assert line_count < 200, f"{path.name} has {line_count} lines"


def test_generated_files_have_no_emojis_and_exist() -> None:
    for relative in GENERATED_FILES:
        path = ROOT / relative
        assert path.is_file(), f"missing generated file: {relative}"
        assert not EMOJI_RE.search(path.read_text(encoding="utf-8")), f"emoji found in {relative}"


def test_examples_cover_five_scenarios() -> None:
    text = (ROOT / "references" / "examples.md").read_text(encoding="utf-8")
    for heading in (
        "## 1. Clean",
        "## 2. Auto-Fixed",
        "## 3. Decision Needed",
        "## 4. Incomplete",
        "## 5. Bypassed",
    ):
        assert heading in text


def test_lint_script_accepts_skill() -> None:
    proc = run([sys.executable, str(ROOT / "scripts" / "lint_skill.py"), str(SKILL_PATH)], cwd=ROOT)
    assert proc.returncode == 0, proc.stderr
    assert "OK:" in proc.stdout


@pytest.mark.parametrize(
    "mutate",
    [
        lambda text: text.replace("## The Audit Loop", "## Loop"),
        lambda text: text.replace("name: autoguard", "name: other"),
        lambda text: text + "\n" + chr(0x1F600) + "\n",
        lambda text: text + "\nlorem ipsum\n",
        lambda text: text + "\n" + ("x\n" * 500),
        lambda text: "\n".join(text.splitlines()[1:]),
    ],
    ids=["missing-section", "wrong-name", "emoji", "placeholder", "too-long", "no-frontmatter"],
)
def test_lint_script_rejects_invalid_skill(tmp_path: Path, mutate) -> None:
    bad = tmp_path / "SKILL.md"
    bad.write_text(mutate(read_skill()), encoding="utf-8")
    proc = run([sys.executable, str(ROOT / "scripts" / "lint_skill.py"), str(bad)], cwd=ROOT)
    assert proc.returncode != 0
    assert "ERROR:" in proc.stderr


def test_install_script_copies_skill_for_claude(tmp_path: Path) -> None:
    env = os.environ.copy()
    env["HOME"] = str(tmp_path)
    proc = run(["bash", str(ROOT / "install.sh"), "--tool=claude"], cwd=tmp_path, env=env)
    assert proc.returncode == 0, proc.stderr
    target = tmp_path / ".claude" / "skills" / "autoguard" / "SKILL.md"
    assert target.read_text(encoding="utf-8") == read_skill()


def test_install_script_auto_detects_cursor(tmp_path: Path) -> None:
    (tmp_path / ".cursor").mkdir()
    env = os.environ.copy()
    env["HOME"] = str(tmp_path / "home")
    proc = run(["bash", str(ROOT / "install.sh")], cwd=tmp_path, env=env)
    assert proc.returncode == 0, proc.stderr
    target = tmp_path / ".cursor" / "skills" / "autoguard" / "SKILL.md"
    assert target.is_file()


def test_install_script_rejects_unknown_tool(tmp_path: Path) -> None:
    proc = run(["bash", str(ROOT / "install.sh"), "--tool=unknown"], cwd=tmp_path)
    assert proc.returncode != 0
    assert "unsupported tool" in proc.stderr


def test_report_script_formats_clean_and_incomplete(tmp_path: Path) -> None:
    clean = {
        "files": ["login.py"], "fixed": [], "needs_decision": [],
        "unresolved": [], "tests": {"status": "pass", "passed": 4, "total": 4},
    }
    proc = run(
        [sys.executable, str(ROOT / "scripts" / "report.py")],
        input=json.dumps(clean), cwd=ROOT,
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == "Audited login.py - no issues found. Tests pass. Nothing pending."

    incomplete = {
        "files": ["login.py"], "fixed": [{"summary": "Null guard", "fix": "added guard"}],
        "needs_decision": [], "unresolved": ["caller in admin.ts"], "rounds": 3,
        "limit_reason": "rounds", "tests": {"status": "pass", "passed": 4, "total": 4},
    }
    payload = tmp_path / "result.json"
    payload.write_text(json.dumps(incomplete), encoding="utf-8")
    proc = run([sys.executable, str(ROOT / "scripts" / "report.py"), str(payload)], cwd=ROOT)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.splitlines() == [
        "Audit incomplete after 3 rounds.",
        "Resolved: 1 issues",
        "Unresolved: caller in admin.ts",
        "Reason: rounds limit reached",
    ]

    detailed = {
        "files": ["login.py"], "fixed": [{"summary": "Unused import", "fix": "removed"}],
        "needs_decision": [{"summary": "Signature changed", "why": "Breaks caller.", "options": "Revert or update."}],
        "unresolved": ["caller in admin.ts"], "tests": {"status": "pass", "passed": 8, "total": 8},
    }
    proc = run(
        [sys.executable, str(ROOT / "scripts" / "report.py"), "--style", "detailed"],
        input=json.dumps(detailed), cwd=ROOT,
    )
    assert proc.returncode == 0, proc.stderr
    assert "Audited login.py - 2 issues found, 1 fixed, 1 needs your decision." in proc.stdout
    assert "Fixed:\n1. Unused import - removed" in proc.stdout
    assert "Needs your decision:\n1. Signature changed\n   Breaks caller.\n   Revert or update." in proc.stdout
    assert "Tests: 8/8 pass" in proc.stdout
    assert "Unresolved: caller in admin.ts" in proc.stdout
