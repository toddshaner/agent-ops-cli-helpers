from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .common import RUNTIME_ERROR, load_json, print_error


def run(root: Path, config_path: Path) -> int:
    config = load_json(config_path)
    allowed = set(config.get("allowed_root_entries", []))
    required = set(config.get("required_root_entries", []))
    excluded = set(config.get("exclude_root_entries", []))

    if not allowed:
        raise RuntimeError("Config must define allowed_root_entries")

    if not root.exists() or not root.is_dir():
        raise RuntimeError(f"Root is not a directory: {root}")

    actual = {path.name for path in root.iterdir() if path.name not in excluded}
    unexpected = sorted(actual - allowed)
    missing = sorted(required - actual)
    status = "PASS" if not unexpected and not missing else "FLAG"

    print("ROOT AUDIT")
    print(f"Status: {status}")
    print(f"Allowed entries present: {len(actual & allowed)}/{len(allowed)}")

    if missing:
        print("Missing required entries:")
        for name in missing:
            print(f"  - {name}")

    if unexpected:
        print("Unexpected root entries:")
        for name in unexpected:
            print(f"  - {name}")

    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit approved top-level workspace entries.")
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
