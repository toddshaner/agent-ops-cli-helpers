from __future__ import annotations

import json
import sys
from pathlib import Path

RUNTIME_ERROR = 2


def print_error(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)


def load_json(path: Path) -> dict:
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except FileNotFoundError as exc:
        raise RuntimeError(f"Config not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Config is not valid JSON: {path}: {exc}") from exc


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise RuntimeError(f"File not found: {path}") from exc
    except UnicodeDecodeError as exc:
        raise RuntimeError(f"File is not UTF-8 text: {path}") from exc


def relative_display(root: Path, path: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def iter_matching_files(root: Path, globs: list[str], exclude_dirs: list[str] | None = None) -> list[Path]:
    excluded = set(exclude_dirs or [])
    files: list[Path] = []
    for pattern in globs:
        for path in root.glob(pattern):
            if not path.is_file():
                continue
            if any(part in excluded for part in path.relative_to(root).parts):
                continue
            files.append(path)
    return sorted(set(files))
