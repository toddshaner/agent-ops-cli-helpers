from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from .common import RUNTIME_ERROR, load_json, print_error, read_text


def count_words(text: str) -> int:
    return len(re.findall(r"\b[\w'-]+\b", text))


def run(paths: list[Path], rules_path: Path, mode: str) -> int:
    rules = load_json(rules_path)
    mode_rules = rules.get("modes", {}).get(mode)
    if mode_rules is None:
        raise RuntimeError(f"Unknown lint mode: {mode}")

    banned_terms = mode_rules.get("banned_terms", [])
    max_words = mode_rules.get("max_words")
    allow_em_dash = bool(mode_rules.get("allow_em_dash", False))
    violations: list[str] = []

    for path in paths:
        text = read_text(path)
        lines = text.splitlines()

        if max_words is not None and count_words(text) > int(max_words):
            violations.append(f"{path}: word count exceeds {max_words}")

        if not allow_em_dash:
            for line_number, line in enumerate(lines, start=1):
                if "—" in line:
                    violations.append(f"{path}:{line_number}: em dash")

        for term in banned_terms:
            pattern = re.compile(r"\b" + re.escape(term) + r"\b", re.IGNORECASE)
            for line_number, line in enumerate(lines, start=1):
                if pattern.search(line):
                    violations.append(f"{path}:{line_number}: banned term '{term}'")

    print("STYLE LINT")
    print(f"Mode: {mode}")
    print(f"Status: {'PASS' if not violations else 'FAIL'}")
    for violation in violations:
        print(f"  - {violation}")
    return 1 if violations else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run configurable writing-style checks.")
    parser.add_argument("paths", nargs="+", type=Path)
    parser.add_argument("--rules", required=True, type=Path)
    parser.add_argument("--mode", required=True)
    args = parser.parse_args(argv)

    try:
        return run([path.resolve() for path in args.paths], args.rules.resolve(), args.mode)
    except RuntimeError as exc:
        print_error(str(exc))
        return RUNTIME_ERROR


if __name__ == "__main__":
    sys.exit(main())
