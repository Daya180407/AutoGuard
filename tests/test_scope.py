from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import scope  # noqa: E402


def write(path: Path, text: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_python_blast_radius(tmp_path: Path) -> None:
    write(tmp_path / "pyproject.toml", "[project]\nname = 'demo'\n")
    write(tmp_path / "Cargo.toml", "[package]\nname = 'demo'\n")
    write(tmp_path / "pkg" / "__init__.py")
    write(tmp_path / "pkg" / "service.py", "from .helper import clean\nfrom pkg.constants import LIMIT\n")
    write(tmp_path / "pkg" / "helper.py", "def clean(value):\n    return value\n")
    write(tmp_path / "pkg" / "constants.py", "LIMIT = 10\n")
    write(tmp_path / "pkg" / "sibling.py", "VALUE = 1\n")
    write(tmp_path / "pkg" / "caller.py", "from .service import run\n")
    write(tmp_path / "other" / "consumer.py", "from pkg.service import run\n")
    write(tmp_path / "untouched.py", "VALUE = 2\n")

    result = scope.resolve_scope(tmp_path, ["pkg/service.py"])

    assert result["changed"] == ["pkg/service.py"]
    assert result["direct_imports"] == ["pkg/constants.py", "pkg/helper.py"]
    assert result["direct_importers"] == ["other/consumer.py", "pkg/caller.py"]
    assert result["siblings"] == [
        "pkg/__init__.py", "pkg/caller.py", "pkg/constants.py", "pkg/helper.py", "pkg/sibling.py",
    ]
    assert result["config"] == ["pyproject.toml"]
    assert "untouched.py" not in result["all"]
    assert "Cargo.toml" not in result["all"]
    assert "pkg/service.py" in result["all"]
    assert "other/consumer.py" in result["all"]


def test_python_src_layout(tmp_path: Path) -> None:
    write(tmp_path / "src" / "pkg" / "__init__.py")
    write(tmp_path / "src" / "pkg" / "a.py", "from pkg.b import VALUE\n")
    write(tmp_path / "src" / "pkg" / "b.py", "VALUE = 1\n")

    result = scope.resolve_scope(tmp_path, "src/pkg/a.py")

    assert result["direct_imports"] == ["src/pkg/b.py"]
    assert scope.direct_imports("src/pkg/a.py", tmp_path) == ["src/pkg/b.py"]


def test_js_ts_blast_radius(tmp_path: Path) -> None:
    write(tmp_path / "package.json", "{\"name\": \"demo\"}\n")
    write(tmp_path / "tsconfig.json", "{}\n")
    write(tmp_path / "README.md", "# Demo\n")
    write(tmp_path / "src" / "types.ts", "export type Point = { x: number; y: number };\n")
    write(tmp_path / "src" / "polyfill.ts", "export {};\n")
    write(tmp_path / "src" / "math.ts", 'import { Point } from "./types";\nimport "./polyfill.js";\n')
    write(tmp_path / "src" / "use.ts", 'import { add } from "./math";\n')
    write(tmp_path / "src" / "other.ts", 'import { Point } from "./types";\n')
    write(tmp_path / "src" / "deep" / "nested.ts", 'import { add } from "../math";\n')
    write(tmp_path / "src" / "deep" / "unrelated.ts", "export const value = 1;\n")

    result = scope.resolve_scope(tmp_path, ["src/math.ts"])

    assert result["changed"] == ["src/math.ts"]
    assert result["direct_imports"] == ["src/polyfill.ts", "src/types.ts"]
    assert result["direct_importers"] == ["src/deep/nested.ts", "src/use.ts"]
    assert result["siblings"] == ["src/other.ts", "src/polyfill.ts", "src/types.ts", "src/use.ts"]
    assert result["config"] == ["package.json", "tsconfig.json"]
    assert "README.md" not in result["all"]
    assert "src/deep/unrelated.ts" not in result["all"]


def test_always_in_scope_adds_existing_files_only(tmp_path: Path) -> None:
    write(tmp_path / "src" / "app.ts", "export const app = true;\n")
    write(tmp_path / "docs" / "guide.md", "# Guide\n")
    write(tmp_path / "package.json", "{}\n")

    result = scope.resolve_scope(tmp_path, ["src/app.ts"], ["docs/guide.md", "missing.md", "package.json"])

    assert result["always_in_scope"] == ["docs/guide.md", "package.json"]
    assert result["config"] == ["package.json"]
    assert result["all"] == ["docs/guide.md", "package.json", "src/app.ts"]


def test_missing_changed_file_is_kept_and_outside_path_is_rejected(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    repo.mkdir()
    write(repo / "src" / "remaining.ts", "export const value = 1;\n")

    result = scope.resolve_scope(repo, ["src/deleted.ts"])
    assert result["changed"] == ["src/deleted.ts"]
    assert result["siblings"] == ["src/remaining.ts"]
    assert "src/deleted.ts" in result["all"]

    outside = tmp_path / "outside.py"
    write(outside, "VALUE = 1\n")
    with pytest.raises(ValueError, match="outside repository"):
        scope.resolve_scope(repo, [outside])


def test_unresolved_imports_for_python_and_js(tmp_path: Path) -> None:
    write(tmp_path / "pkg" / "__init__.py")
    write(tmp_path / "pkg" / "good.py", "VALUE = 1\n")
    write(tmp_path / "pkg" / "broken_py.py", "from .missing import thing\nimport external_package\n")
    write(tmp_path / "pkg" / "broken_js.js", 'import x from "./nowhere";\nimport fs from "fs";\n')
    write(tmp_path / "pkg" / "good.js", "VALUE = 1;\n")
    write(tmp_path / "pkg" / "good_js.js", 'import x from "./good.js";\nimport path from "path";\n')

    assert scope.find_unresolved_imports("pkg/broken_py.py", tmp_path) == [".missing"]
    assert scope.find_unresolved_imports("pkg/broken_js.js", tmp_path) == ["./nowhere"]
    assert scope.find_unresolved_imports("pkg/good_js.js", tmp_path) == []
    assert scope.find_unresolved_imports("pkg/good.py", tmp_path) == []


def test_scope_cli_outputs_json(tmp_path: Path) -> None:
    write(tmp_path / "app.py", "VALUE = 1\n")
    write(tmp_path / "use.py", "from app import VALUE\n")
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "scope.py"), str(tmp_path), "app.py"],
        text=True, capture_output=True,
    )
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert data["changed"] == ["app.py"]
    assert data["direct_importers"] == ["use.py"]
    assert data["siblings"] == ["use.py"]


def test_scope_cli_rejects_outside_path(tmp_path: Path) -> None:
    outside = tmp_path.parent / "outside.py"
    write(outside, "VALUE = 1\n")
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "scope.py"), str(tmp_path), str(outside)],
        text=True, capture_output=True,
    )
    assert proc.returncode != 0
    assert "outside repository" in proc.stderr
