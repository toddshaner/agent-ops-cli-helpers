from __future__ import annotations

import argparse
import fnmatch
import sys
from pathlib import Path

from .common import RUNTIME_ERROR, load_json, print_error, relative_display


def is_exception(relative_path: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(relative_path, pattern) for pattern in patterns)


def run(root: Path, config_path: Path) -> int:
    config = load_json(config_path)
    limit_mb = float(config.get("max_mb", 50))
    exceptions = config.get("exceptions", [])
    limit_bytes = int(limit_mb * 1024 * 1024)
    flagged = []

    for path in root.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        rel = relative_display(root, path)
        if path.stat().st_size > limit_bytes and not is_exception(rel, exceptions):
            flagged.append((rel, path.stat().st_size / (1024 * 1024)))

    print("LARGE-FILE AUDIT")
    print(f"Status: {'PASS' if not flagged else 'FLAG'}")
    for rel, size in flagged:
        print(f"  - {rel} ({size:.1f} MB)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Flag large files outside documented exceptions.")
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--config", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        return run(args.root.resolve(), args.config.resolve())
    except RuntimeError as exc:
        print_error(str(exc))
        return RUNTIME_ERROR


if __name__ == "__main__":
    sys.exit(main())
