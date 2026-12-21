#!/usr/bin/env python3
"""Format AutoGuard audit results in detailed or terse mode."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def _files_label(files: Any) -> str:
    if isinstance(files, str):
        return files
    if files:
        return ", ".join(str(item) for item in files)
    return "(no files)"


def _as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def _fixed_lines(items: list[Any]) -> list[str]:
    lines: list[str] = []
    for index, item in enumerate(items, 1):
        if isinstance(item, str):
            lines.append(f"{index}. {item}")
            continue
        summary = str(item.get("summary", ""))
        fix = str(item.get("fix", ""))
        lines.append(f"{index}. {summary}" + (f" - {fix}" if fix else ""))
    return lines


def _decision_lines(items: list[Any]) -> list[str]:
    lines: list[str] = []
    for index, item in enumerate(items, 1):
        if isinstance(item, str):
            lines.append(f"{index}. {item}")
            continue
        lines.append(f"{index}. {item.get('summary', '')}")
        if item.get("why"):
            lines.append(f"   {item['why']}")
        if item.get("options"):
            lines.append(f"   {item['options']}")
    return lines


def _unresolved_text(items: list[Any]) -> str:
    labels: list[str] = []
    for item in items:
        if isinstance(item, str):
            labels.append(item)
        elif isinstance(item, dict):
            labels.append(str(item.get("summary", "")))
        else:
            labels.append(str(item))
    labels = [label for label in labels if label]
    return "; ".join(labels) if labels else "none"


def _tests_line(tests: dict[str, Any]) -> str:
    status = str(tests.get("status", "unknown")).lower()
    passed = int(tests.get("passed", 0) or 0)
    total = int(tests.get("total", 0) or 0)
    if status == "pass":
        return f"Tests: {passed}/{total} pass"
    if status == "fail":
        return f"Tests: {passed}/{total} pass" if total else "Tests: fail"
    if status == "none":
        return "Tests: no tests found"
    return "Tests: not run"


def _incomplete(data: dict[str, Any], fixed: list[Any], unresolved: list[Any]) -> str:
    rounds = data.get("rounds", 1)
    reason = data.get("limit_reason", "rounds")
    return "\n".join([
        f"Audit incomplete after {rounds} rounds.",
        f"Resolved: {len(fixed)} issues",
        f"Unresolved: {_unresolved_text(unresolved)}",
        f"Reason: {reason} limit reached",
    ])


def format_report(data: dict[str, Any], style: str = "detailed") -> str:
    if style not in ("detailed", "terse"):
        raise ValueError(f"unsupported report style: {style}")
    files = _files_label(data.get("files", []))
    fixed = _as_list(data.get("fixed"))
    decisions = _as_list(data.get("needs_decision", data.get("decisions")))
    unresolved = _as_list(data.get("unresolved"))
    tests = data.get("tests") or {}
    if isinstance(tests, str):
        tests = {"status": tests}
    status = str(tests.get("status", "unknown")).lower()
    limit_reason = data.get("limit_reason")

    if limit_reason and unresolved:
        return _incomplete(data, fixed, unresolved)

    clean = not fixed and not decisions and not unresolved and status == "pass"
    if clean:
        return f"Audited {files} - no issues found. Tests pass. Nothing pending."

    if style == "terse":
        tests_word = "pass" if status == "pass" else "fail"
        return f"Audited {files} - {len(fixed)} fixed, {len(decisions)} decision needed. Tests {tests_word}."

    found = data.get("issues_found")
    if found is None:
        found = len(fixed) + len(decisions)
        if found == 0:
            found = len(unresolved)
    lines = [f"Audited {files} - {found} issues found, {len(fixed)} fixed, {len(decisions)} needs your decision."]
    if fixed:
        lines += ["", "Fixed:"] + _fixed_lines(fixed)
    if decisions:
        lines += ["", "Needs your decision:"] + _decision_lines(decisions)
    lines += ["", _tests_line(tests), f"Unresolved: {_unresolved_text(unresolved)}"]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Format AutoGuard audit JSON.")
    parser.add_argument("path", nargs="?", default="-", help="JSON file, or - for stdin")
    parser.add_argument("--style", choices=("detailed", "terse"), default="detailed")
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.path == "-" else Path(args.path).read_text(encoding="utf-8")
        data = json.loads(raw)
    except (OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(format_report(data, args.style))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
