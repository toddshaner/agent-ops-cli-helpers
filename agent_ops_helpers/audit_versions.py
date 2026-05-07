from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from .common import RUNTIME_ERROR, print_error, relative_display

VERSION_PATTERN = re.compile(r"(?:\bv\d+\b|_old\b|copy of|\(\d+\)|-expanded\b)", re.IGNORECASE)


def run(root: Path) -> int:
    if not root.exists() or not root.is_dir():
        raise RuntimeError(f"Root is not a directory: {root}")

    hits = []
    for path in root.rglob("*"):
        if path.is_file() and ".git" not in path.parts and VERSION_PATTERN.search(path.name):
            hits.append(path)

    print("VERSION-SPRAWL AUDIT")
    print(f"Status: {'PASS' if not hits else 'FLAG'}")
    for path in hits:
        print(f"  - {relative_display(root, path)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Flag filenames that look like versions or copies.")
    parser.add_argument("--root", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        return run(args.root.resolve())
    except RuntimeError as exc:
        print_error(str(exc))
        return RUNTIME_ERROR


if __name__ == "__main__":
    sys.exit(main())
