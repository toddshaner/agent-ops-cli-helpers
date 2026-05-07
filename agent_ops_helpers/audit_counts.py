from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

from .common import RUNTIME_ERROR, load_json, print_error, read_text, relative_display


def check_status_tokens(root: Path, check: dict) -> list[str]:
    path = root / check["path"]
    text = read_text(path)
    pattern = re.compile(check["line_pattern"])
    valid = set(check["valid_tokens"])
    group = check.get("token_group", "status")
    issues: list[str] = []
    matched = 0

    for line_number, line in enumerate(text.splitlines(), start=1):
        match = pattern.search(line)
        if not match:
            continue
        matched += 1
        token = match.group(group)
        if token not in valid:
            issues.append(f"{relative_display(root, path)}:{line_number}: invalid status token '{token}'")

    if matched == 0 and check.get("require_matches", True):
        issues.append(f"{relative_display(root, path)}: no status-token lines matched")

    return issues


def check_expected_count(root: Path, check: dict) -> list[str]:
    stated_path = root / check["path"]
    stated_text = read_text(stated_path)
    stated_pattern = re.compile(check["stated_pattern"])
    stated_match = stated_pattern.search(stated_text)
    if not stated_match:
        return [f"{relative_display(root, stated_path)}: stated count pattern not found"]

    stated = int(stated_match.group(check.get("count_group", "count")))
    actual_config = check["actual"]
    if actual_config["type"] != "line_matches":
        return [f"{check['id']}: unsupported actual count type '{actual_config['type']}'"]

    actual_path = root / actual_config["path"]
    actual_text = read_text(actual_path)
    actual_pattern = re.compile(actual_config["pattern"])
    actual = sum(1 for line in actual_text.splitlines() if actual_pattern.search(line))

    if stated != actual:
        return [f"{check['id']}: stated {stated}, actual {actual}"]
    return []


def check_recent_date(root: Path, check: dict) -> list[str]:
    path = root / check["path"]
    text = read_text(path)
    match = re.search(check["pattern"], text)
    if not match:
        return [f"{relative_display(root, path)}: date pattern not found"]

    value = date.fromisoformat(match.group(check.get("date_group", "date")))
    age = (date.today() - value).days
    if age > int(check["max_age_days"]):
        return [f"{check['id']}: date is {age} days old, max is {check['max_age_days']}"]
    return []


CHECK_TYPES = {
    "status_tokens": check_status_tokens,
    "expected_count": check_expected_count,
    "recent_date": check_recent_date,
}


def run(root: Path, config_path: Path) -> int:
    config = load_json(config_path)
    checks = config.get("checks", [])
    if not checks:
        raise RuntimeError("Config must define checks")

    all_issues: list[str] = []
    print("COUNT AUDIT")

    for check in checks:
        check_type = check.get("type")
        checker = CHECK_TYPES.get(check_type)
        if checker is None:
            raise RuntimeError(f"Unsupported check type: {check_type}")

        issues = checker(root, check)
        if issues:
            print(f"[FLAG] {check['id']}")
            all_issues.extend(issues)
        else:
            print(f"[PASS] {check['id']}")

    print(f"Status: {'PASS' if not all_issues else 'FLAG'}")
    if all_issues:
        print("Issues:")
        for issue in all_issues:
            print(f"  - {issue}")

    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit configured counts and status tokens.")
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
