from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .common import RUNTIME_ERROR, print_error, relative_display


def run(root: Path, max_files: int) -> int:
    if not root.exists() or not root.is_dir():
        raise RuntimeError(f"Root is not a directory: {root}")

    flagged = []
    for path in root.rglob("*"):
        if not path.is_dir() or ".git" in path.parts:
            continue
        file_count = sum(1 for child in path.iterdir() if child.is_file())
        dir_count = sum(1 for child in path.iterdir() if child.is_dir())
        if file_count <= max_files and dir_count == 0:
            flagged.append((path, file_count))

    print("EMPTY-FOLDER AUDIT")
    print(f"Status: {'PASS' if not flagged else 'FLAG'}")
    for path, count in flagged:
        print(f"  - {relative_display(root, path)} ({count} files)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Flag empty or near-empty folders.")
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--max-files", default=0, type=int)
    args = parser.parse_args(argv)
    try:
        return run(args.root.resolve(), args.max_files)
    except RuntimeError as exc:
        print_error(str(exc))
        return RUNTIME_ERROR


if __name__ == "__main__":
    sys.exit(main())
