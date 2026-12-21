#!/usr/bin/env python3
"""Validate SKILL.md structure against AutoGuard requirements."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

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
    "audit",
    "verify",
    "check",
    "done",
    "fixed",
    "complete",
    "code change",
    "code edit",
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
PLACEHOLDER_RE = re.compile(
    r"\b(?:TODO|TBD|FIXME|XXX)\b|lorem ipsum|\[insert[^\]]*\]|<placeholder>|\{\{[^}]+\}\}",
    re.IGNORECASE,
)
HEADING_RE = re.compile(r"^##\s+(.+?)\s*$")


def parse_frontmatter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            data: dict[str, str] = {}
            for raw in lines[1:index]:
                line = raw.strip()
                if not line or line.startswith("#") or ":" not in line:
                    continue
                key, value = line.split(":", 1)
                data[key.strip()] = value.strip().strip("\"'")
            return data
    return None


def h2_headings(text: str) -> list[str]:
    headings: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = HEADING_RE.match(line)
        if match:
            headings.append(match.group(1))
    return headings


def lint(text: str) -> list[str]:
    errors: list[str] = []
    line_count = len(text.splitlines())
    if line_count >= 500:
        errors.append(f"SKILL.md must be under 500 lines (found {line_count}).")

    frontmatter = parse_frontmatter(text)
    if frontmatter is None:
        errors.append("Missing YAML frontmatter delimited by --- lines.")
    else:
        if frontmatter.get("name") != "autoguard":
            errors.append('Frontmatter name must be "autoguard".')
        description = frontmatter.get("description", "")
        if not description:
            errors.append("Frontmatter description is missing.")
        else:
            missing_keywords = [word for word in REQUIRED_KEYWORDS if word not in description.lower()]
            if missing_keywords:
                errors.append("Description is missing trigger keywords: " + ", ".join(missing_keywords) + ".")

    headings = h2_headings(text)
    missing = [section for section in REQUIRED_SECTIONS if section not in headings]
    extra = [section for section in headings if section not in REQUIRED_SECTIONS]
    if missing:
        errors.append("Missing required sections: " + ", ".join(missing) + ".")
    if extra:
        errors.append("Unexpected level-2 sections: " + ", ".join(extra) + ".")
    if not missing and not extra and headings != REQUIRED_SECTIONS:
        errors.append("Sections are present but not in the required order: " + ", ".join(REQUIRED_SECTIONS) + ".")

    emoji_lines = [str(number) for number, line in enumerate(text.splitlines(), 1) if EMOJI_RE.search(line)]
    if emoji_lines:
        errors.append("Emoji found on line(s): " + ", ".join(emoji_lines) + ".")

    placeholder_matches = PLACEHOLDER_RE.findall(text)
    if placeholder_matches:
        unique = sorted({match if isinstance(match, str) else match[0] for match in placeholder_matches})
        errors.append("Placeholder text found: " + ", ".join(unique) + ".")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate an AutoGuard SKILL.md file.")
    parser.add_argument("path", nargs="?", default="SKILL.md", help="Path to SKILL.md")
    args = parser.parse_args(argv)
    path = Path(args.path)
    if not path.is_file():
        print(f"ERROR: file not found: {path}", file=sys.stderr)
        return 1
    text = path.read_text(encoding="utf-8")
    errors = lint(text)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"OK: {path} passes structure checks ({len(text.splitlines())} lines).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
