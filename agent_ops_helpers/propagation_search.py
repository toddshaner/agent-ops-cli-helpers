from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from .common import RUNTIME_ERROR, iter_matching_files, load_json, print_error, read_text, relative_display


def destination_files(root: Path, destination: dict) -> list[Path]:
    files: list[Path] = []
    for item in destination.get("paths", []):
        path = root / item
        if path.is_file():
            files.append(path)
    files.extend(iter_matching_files(root, destination.get("globs", []), destination.get("exclude_dirs", [])))
    return sorted(set(files))


def run(root: Path, config_path: Path, terms: list[str], case_sensitive: bool) -> int:
    config = load_json(config_path)
    destinations = config.get("destinations", [])
    if not destinations:
        raise RuntimeError("Config must define destinations")
    if not terms:
        raise RuntimeError("At least one search term is required")

    flags = 0 if case_sensitive else re.IGNORECASE
    patterns = [(term, re.compile(re.escape(term), flags)) for term in terms]
    total_hits = 0

    print("PROPAGATION SEARCH")
    print(f"Destinations: {len(destinations)}")

    for destination in destinations:
        dest_hits = 0
        files = destination_files(root, destination)
        print(f"[{destination['id']}] bucket={destination.get('bucket', 'active')} files={len(files)}")

        for path in files:
            try:
                lines = read_text(path).splitlines()
            except RuntimeError:
                continue
            for line_number, line in enumerate(lines, start=1):
                matched_terms = [term for term, pattern in patterns if pattern.search(line)]
                if matched_terms:
                    dest_hits += 1
                    total_hits += 1
                    joined = ", ".join(matched_terms)
                    print(f"  {relative_display(root, path)}:{line_number}: {joined}: {line.strip()}")

        print(f"  hits={dest_hits}")

    print(f"Status: {'MATCH' if total_hits else 'NO_MATCH'}")
    print(f"Total hits: {total_hits}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Search configured propagation destinations.")
    parser.add_argument("terms", nargs="+")
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--case-sensitive", action="store_true")
    args = parser.parse_args(argv)
    try:
        return run(args.root.resolve(), args.config.resolve(), args.terms, args.case_sensitive)
    except RuntimeError as exc:
        print_error(str(exc))
        return RUNTIME_ERROR


if __name__ == "__main__":
    sys.exit(main())
