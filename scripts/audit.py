#!/usr/bin/env python3
"""Run static AutoGuard checks in a repo directory."""
from __future__ import annotations
import argparse, importlib.util, json, os, re, subprocess, sys, tomllib
from pathlib import Path
try:
    import report, scope
except ImportError:
    from scripts import report, scope
DEFAULTS = {"max_rounds": 3, "max_files": 10, "max_new_lines": 50, "timeout_seconds": 120,
            "report_style": "detailed", "skip_categories": [], "always_in_scope": [],
            "bypass_phrases": ["skip audit", "don't audit", "no audit needed", "just ship it", "no need to verify"]}
CATEGORIES = {"compile": "Compile and Types", "tests": "Tests", "null_empty": "Null and Empty",
              "error_paths": "Error Paths", "broken_references": "Broken References",
              "sibling_callers": "Sibling Callers", "dead_code": "Dead Code",
              "api_contract": "API Contract", "security": "Security Basics"}
CATEGORY_ORDER = list(CATEGORIES)
SKIP_ALIASES = {"compile": "compile", "compile_and_types": "compile", "tests": "tests",
                "null_empty": "null_empty", "null_and_empty": "null_empty", "error_paths": "error_paths",
                "broken_references": "broken_references", "sibling_callers": "sibling_callers",
                "dead_code": "dead_code", "api_contract": "api_contract"}


def _config(repo):
    cfg = dict(DEFAULTS)
    path = repo / ".autoguard.toml"
    if path.is_file():
        try:
            loaded = tomllib.loads(path.read_text(encoding="utf-8")).get("autoguard", {})
            if isinstance(loaded, dict):
                cfg.update({key: value for key, value in loaded.items() if key in DEFAULTS})
        except (OSError, tomllib.TOMLDecodeError):
            pass
    if not isinstance(cfg["timeout_seconds"], (int, float)) or cfg["timeout_seconds"] <= 0:
        cfg["timeout_seconds"] = 120
    if cfg["report_style"] not in ("detailed", "terse"):
        cfg["report_style"] = "detailed"
    for key in ("skip_categories", "always_in_scope"):
        if not isinstance(cfg[key], list):
            cfg[key] = list(DEFAULTS[key])
    cfg["skipped"] = {SKIP_ALIASES.get(str(name).strip().lower()) for name in cfg["skip_categories"]} - {None, "security"}
    return cfg


def _git_changed(repo):
    try:
        out = subprocess.run(["git", "-C", str(repo), "status", "--porcelain", "-uall"], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    return [line[3:].strip().split(" -> ")[-1].strip('"') for line in out.splitlines() if len(line) > 3 and line[3:].strip()]


def _count(text, word):
    match = re.search(rf"(\d+) {word}", text)
    return int(match.group(1)) if match else 0


def _has_tests(repo):
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in {"node_modules", ".git", ".venv", "venv", "__pycache__"} and not d.startswith(".")]
        if any(name.endswith(".py") and (name.startswith("test_") or name.endswith("_test.py") or os.path.basename(root) in {"tests", "test"}) for name in files):
            return True
    return False


def _run_tests(repo, timeout, dry_run):
    if not _has_tests(repo):
        return {"status": "none", "passed": 0, "total": 0, "evidence": "No Python tests found."}, "tests not run: no Python tests found; run project tests manually", None
    runner = "pytest" if importlib.util.find_spec("pytest") else "unittest"
    cmd = [sys.executable, "-m", "pytest", "-q"] if runner == "pytest" else [sys.executable, "-m", "unittest", "discover", "-q"]
    if dry_run:
        return {"status": "unknown", "passed": 0, "total": 0, "evidence": "Tests skipped: " + " ".join(cmd)}, "tests skipped by --dry-run", None
    try:
        proc = subprocess.run(cmd, cwd=str(repo), capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"status": "unknown", "passed": 0, "total": 0, "evidence": f"{runner} timed out."}, f"tests timed out after {timeout}s", "timeout"
    except OSError as exc:
        return {"status": "unknown", "passed": 0, "total": 0, "evidence": str(exc)}, f"tests could not run: {exc}", None
    out = (proc.stdout + "\n" + proc.stderr).strip()
    if runner == "pytest":
        passed = _count(out, "passed")
        failed = _count(out, "failed") + _count(out, "errors?")
        total = passed + failed + _count(out, "skipped")
    else:
        ran = re.search(r"Ran (\d+) test", out)
        total = int(ran.group(1)) if ran else 0
        failed = _count(out, "failures?") + _count(out, "errors?")
        passed = max(total - failed - _count(out, "skipped?"), 0)
    status = "pass" if proc.returncode == 0 else "fail"
    tail = " | ".join(line.strip() for line in out.splitlines()[-2:] if line.strip())
    tests = {"status": status, "passed": passed, "total": total, "evidence": (tail or f"exit {proc.returncode}")[:500]}
    return tests, None if status == "pass" else f"tests failed: {tail or f'exit code {proc.returncode}'}", None


def run_audit(repo, changed=None, dry_run=False):
    repo = repo.resolve()
    cfg = _config(repo)
    files = list(changed) if changed else _git_changed(repo)
    blast = scope.resolve_scope(repo, files, cfg["always_in_scope"])
    files = blast["changed"]
    skipped = cfg["skipped"]
    res = {key: {"id": key, "name": CATEGORIES[key], "status": "SKIPPED", "evidence": "Skipped by config."} for key in CATEGORY_ORDER}
    unresolved, issues_found, limit_reason = [], 0, None
    manual = {
        "null_empty": "Requires agent review; the helper does not infer runtime behavior.",
        "error_paths": "Requires agent review; the helper does not infer runtime behavior.",
        "dead_code": "Unused imports, variables, and files require agent or linter review.",
        "api_contract": "Requires comparison with the previous public API; the helper does not do that.",
        "security": "Security Basics is checked by the agent; the helper does not scan for vulnerabilities.",
    }

    def mark(key, status, evidence):
        res[key].update(status=status, evidence=evidence)

    def add(items, prefix):
        nonlocal issues_found
        issues_found += len(items)
        unresolved.extend(f"{prefix}: {item}" for item in items)

    for key, evidence in manual.items():
        if key not in skipped:
            mark(key, "UNKNOWN", evidence)
    source_files = [rel for rel in blast["all"] if (repo / rel).suffix in scope.SOURCE_EXTS]
    if "compile" not in skipped:
        py_files = [rel for rel in blast["all"] if rel.endswith(".py") and (repo / rel).is_file()]
        errors = []
        for rel in py_files:
            try:
                compile((repo / rel).read_text(encoding="utf-8"), rel, "exec")
            except SyntaxError as exc:
                errors.append(f"{rel}:{exc.lineno}: {exc.msg}")
            except (OSError, UnicodeDecodeError) as exc:
                errors.append(f"{rel}: {exc}")
        if not py_files:
            mark("compile", "UNKNOWN", "No Python files in scope; run the project build/type checker manually.")
        elif errors:
            mark("compile", "NEEDS-DECISION", "; ".join(errors))
            add(errors, "compile error")
        else:
            mark("compile", "PASS", f"Compiled {len(py_files)} Python file(s) without syntax errors.")
    tests = {"status": "unknown", "passed": 0, "total": 0, "evidence": "Tests skipped by config."}
    if "tests" not in skipped:
        tests, test_issue, limit_reason = _run_tests(repo, cfg["timeout_seconds"], dry_run)
        status = tests["status"]
        mark("tests", "PASS" if status == "pass" else "NEEDS-DECISION" if status == "fail" else "UNKNOWN", tests["evidence"])
        if status == "fail":
            issues_found += 1
        if test_issue:
            unresolved.append(test_issue)
    if "broken_references" not in skipped:
        broken = [f"{rel}: {spec}" for rel in source_files for spec in scope.find_unresolved_imports(repo / rel, repo)]
        if broken:
            mark("broken_references", "NEEDS-DECISION", "; ".join(broken))
            add(broken, "broken reference")
        elif not source_files:
            mark("broken_references", "UNKNOWN", "No source files in scope.")
        else:
            mark("broken_references", "PASS", f"Resolved local imports in {len(source_files)} source file(s).")
    if "sibling_callers" not in skipped:
        importers = blast["direct_importers"]
        if importers:
            mark("sibling_callers", "UNKNOWN", "Check signature compatibility in: " + ", ".join(importers))
        else:
            mark("sibling_callers", "PASS", "No direct importers found in existing files.")
    for key in CATEGORY_ORDER:
        if key not in {"tests", "security"} and res[key]["status"] == "UNKNOWN":
            unresolved.append(f"unverified: {res[key]['name']}")
    return {"files": files, "rounds": 1, "issues_found": issues_found, "fixed": [], "needs_decision": [],
            "unresolved": list(dict.fromkeys(unresolved)), "tests": tests, "limit_reason": limit_reason,
            "categories": [res[key] for key in CATEGORY_ORDER]}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run AutoGuard static checks in a repository.")
    parser.add_argument("repo", nargs="?", default=".", help="Repository directory")
    parser.add_argument("--changed", action="append", default=[], help="Changed file; repeat for multiple files")
    parser.add_argument("--dry-run", action="store_true", help="Run static checks only; skip test execution")
    parser.add_argument("--json", action="store_true", help="Print raw JSON instead of a report")
    parser.add_argument("--style", choices=("detailed", "terse"), help="Report style override")
    args = parser.parse_args(argv)
    repo = Path(args.repo).resolve()
    if not repo.is_dir():
        parser.error(f"not a directory: {args.repo}")
    try:
        result = run_audit(repo, args.changed or None, args.dry_run)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True) if args.json else report.format_report(result, args.style or _config(repo)["report_style"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
