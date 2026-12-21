#!/usr/bin/env python3
"""Resolve the direct blast radius of changed files."""
from __future__ import annotations
import argparse, ast, json, os, re
from pathlib import Path
SOURCE_EXTS = {".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"}
JS_EXTS = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs")
SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", ".tox", ".mypy_cache", ".pytest_cache", ".autoguard", ".next", ".nuxt"}
CONFIG_BY_SUFFIX = {
    ".py": ("pyproject.toml", "requirements.txt", "setup.cfg", "setup.py"),
    ".js": ("package.json", "jsconfig.json"), ".jsx": ("package.json", "jsconfig.json"),
    ".ts": ("package.json", "tsconfig.json", "jsconfig.json"),
    ".tsx": ("package.json", "tsconfig.json", "jsconfig.json"),
    ".mjs": ("package.json", "jsconfig.json"), ".cjs": ("package.json", "jsconfig.json"),
    ".go": ("go.mod",), ".rs": ("Cargo.toml",),
}
JS_IMPORT_RE = re.compile(r"""(?:from\s*|import\s*\(?\s*|require\s*\(\s*)['"]([^'"]+)['"]""")

def _relative(path: str | os.PathLike[str], repo: Path) -> str:
    candidate = Path(path)
    if not candidate.is_absolute(): candidate = repo / candidate
    try:
        return candidate.resolve().relative_to(repo).as_posix()
    except ValueError as exc:
        raise ValueError(f"path is outside repository: {path}") from exc

def _source_files(repo: Path) -> list[Path]:
    files: list[Path] = []
    for root, dirs, names in os.walk(repo):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        files.extend((Path(root) / name).resolve() for name in sorted(names) if (Path(root) / name).suffix in SOURCE_EXTS)
    return files

def _module_parts(path: Path, repo: Path) -> list[str]:
    parts = list(path.resolve().relative_to(repo).with_suffix("").parts)
    return parts[:-1] if parts and parts[-1] == "__init__" else parts

def _resolve_python(module: str, repo: Path) -> Path | None:
    parts = [part for part in module.split(".") if part]
    if not parts: return None
    for base in (repo, repo / "src"):
        target = base.joinpath(*parts)
        if target.with_suffix(".py").is_file():
            return target.with_suffix(".py").resolve()
        if (target / "__init__.py").is_file():
            return (target / "__init__.py").resolve()
    return None

def _local_python_root(name: str, repo: Path) -> bool:
    return any((base / name).is_dir() or (base / f"{name}.py").is_file() for base in (repo, repo / "src"))

def _python_imports(path: Path, repo: Path) -> tuple[set[Path], list[str]]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, SyntaxError):
        return set(), []
    parts = _module_parts(path, repo)
    package = parts if path.name == "__init__.py" else parts[:-1]
    found: set[Path] = set()
    broken: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                target = _resolve_python(alias.name, repo)
                if target:
                    found.add(target)
                elif _local_python_root(alias.name.split(".")[0], repo):
                    broken.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            names = [alias.name for alias in node.names if alias.name != "*"]
            if node.level:
                if node.level - 1 > len(package):
                    broken.append("." * node.level + (node.module or ""))
                    continue
                prefix = package[: len(package) - (node.level - 1)] + (node.module.split(".") if node.module else [])
                module_name = ".".join(prefix)
                label = "." * node.level + (node.module or "")
            else:
                module_name = node.module or ""
                label = module_name
            target = _resolve_python(module_name, repo)
            if target:
                found.add(target)
            elif node.level:
                if node.module is not None:
                    broken.append(label)
                    continue
            elif module_name and _local_python_root(module_name.split(".")[0], repo):
                broken.append(label)
                continue
            for name in names:
                child = _resolve_python(f"{module_name}.{name}", repo) if module_name else None
                if child:
                    found.add(child)
    return found, broken

def _resolve_js(spec: str, source: Path, repo: Path) -> Path | None:
    base = (source.parent / spec).resolve()
    try:
        base.relative_to(repo)
    except ValueError:
        return None
    if base.is_file():
        return base
    candidates = [base.with_suffix(ext) for ext in JS_EXTS]
    if not base.suffix or base.is_dir():
        candidates += [base / f"index{ext}" for ext in JS_EXTS]
    return next((candidate.resolve() for candidate in candidates if candidate.is_file()), None)

def _js_imports(path: Path, repo: Path) -> tuple[set[Path], list[str]]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return set(), []
    found: set[Path] = set()
    broken: list[str] = []
    for spec in JS_IMPORT_RE.findall(text):
        if not spec.startswith("."):
            continue
        target = _resolve_js(spec, path, repo)
        if target:
            found.add(target)
        else:
            broken.append(spec)
    return found, broken

def _imports(path: Path, repo: Path) -> tuple[set[Path], list[str]]:
    if path.suffix == ".py":
        return _python_imports(path, repo)
    if path.suffix in JS_EXTS:
        return _js_imports(path, repo)
    return set(), []

def direct_imports(path: str | os.PathLike[str], repo: str | os.PathLike[str]) -> list[str]:
    repo_path = Path(repo).resolve()
    source = Path(path) if Path(path).is_absolute() else repo_path / path
    found, _ = _imports(source.resolve(), repo_path)
    return sorted(item.relative_to(repo_path).as_posix() for item in found)

def find_unresolved_imports(path: str | os.PathLike[str], repo: str | os.PathLike[str]) -> list[str]:
    repo_path = Path(repo).resolve()
    source = Path(path) if Path(path).is_absolute() else repo_path / path
    _, broken = _imports(source.resolve(), repo_path)
    return sorted(set(broken))

def resolve_scope(
    repo: str | os.PathLike[str],
    changed_files: str | os.PathLike[str] | list[str] | list[os.PathLike[str]],
    always_in_scope: list[str] | None = None,
) -> dict[str, list[str]]:
    repo_path = Path(repo).resolve()
    if isinstance(changed_files, (str, os.PathLike)):
        changed_files = [changed_files]
    changed = sorted({_relative(item, repo_path) for item in changed_files})
    sources = _source_files(repo_path)
    imports = {source: _imports(source, repo_path)[0] for source in sources}
    changed_abs = {(repo_path / item).resolve() for item in changed}
    direct: set[Path] = set()
    for target in changed_abs:
        direct |= imports.get(target) or (_imports(target, repo_path)[0] if target.is_file() else set())
    importers = {source for source, targets in imports.items() if targets & changed_abs} - changed_abs
    sibling_dirs = {(repo_path / item).parent.resolve() for item in changed}
    siblings = {source for source in sources if source.parent in sibling_dirs and source not in changed_abs}
    config_names: set[str] = set()
    for item in changed:
        config_names.update(CONFIG_BY_SUFFIX.get(Path(item).suffix, ()))
    config = sorted(name for name in config_names if (repo_path / name).is_file())
    extra = set()
    for item in always_in_scope or []:
        rel = _relative(item, repo_path)
        if (repo_path / rel).is_file():
            extra.add(rel)
    def rels(paths: set[Path]) -> list[str]:
        return sorted(path.relative_to(repo_path).as_posix() for path in paths)
    direct_rel, importer_rel, sibling_rel = rels(direct), rels(importers), rels(siblings)
    all_files = sorted(set(changed) | set(direct_rel) | set(importer_rel) | set(sibling_rel) | set(config) | extra)
    return {
        "changed": changed, "direct_imports": direct_rel, "direct_importers": importer_rel,
        "siblings": sibling_rel, "config": config, "always_in_scope": sorted(extra), "all": all_files,
    }

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Resolve the direct blast radius of changed files.")
    parser.add_argument("repo", help="Repository root")
    parser.add_argument("changed", nargs="+", help="Changed file path(s), relative to the repo or absolute")
    parser.add_argument("--always-in-scope", action="append", default=[], help="Extra file to include")
    args = parser.parse_args(argv)
    try:
        result = resolve_scope(args.repo, args.changed, args.always_in_scope)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
