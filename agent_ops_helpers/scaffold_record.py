from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

from .common import RUNTIME_ERROR, print_error, read_text, relative_display

SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def render_template(text: str, values: dict[str, str]) -> str:
    rendered = text
    for key, value in values.items():
        rendered = rendered.replace("{{" + key + "}}", value)
    return rendered


def nested_slug_matches(root: Path, slug: str) -> list[Path]:
    if not root.exists():
        return []
    return [path for path in root.rglob(slug) if path.is_dir()]


def run(
    name: str,
    slug: str,
    root: Path,
    template_dir: Path,
    records_dir: str,
    collision_roots: list[str],
) -> int:
    if not SLUG_PATTERN.match(slug):
        raise RuntimeError("Slug must be lowercase letters/numbers separated by hyphens")
    if not root.exists() or not root.is_dir():
        raise RuntimeError(f"Root is not a directory: {root}")
    if not template_dir.exists() or not template_dir.is_dir():
        raise RuntimeError(f"Template directory is not a directory: {template_dir}")

    target_root = root / records_dir
    target = target_root / slug
    collision_paths = [target]
    collision_paths.extend(match for item in collision_roots for match in nested_slug_matches(root / item, slug))
    existing = [path for path in collision_paths if path.exists()]
    if existing:
        joined = ", ".join(relative_display(root, path) for path in existing)
        raise RuntimeError(f"Record slug already exists: {joined}")

    templates = sorted(template_dir.glob("*.md"))
    if not templates:
        raise RuntimeError(f"No markdown templates found in {template_dir}")

    values = {
        "name": name,
        "slug": slug,
        "date": date.today().isoformat(),
    }
    rendered_files: list[tuple[str, str]] = []
    for template in templates:
        text = read_text(template)
        rendered_files.append((template.name, render_template(text, values)))

    target.mkdir(parents=True, exist_ok=False)
    for filename, content in rendered_files:
        (target / filename).write_text(content, encoding="utf-8")

    print(f"Created {relative_display(root, target)}")
    print(f"Files written: {len(rendered_files)}")
    for filename, _content in rendered_files:
        print(f"  - {filename}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scaffold a new record folder from templates.")
    parser.add_argument("name")
    parser.add_argument("slug")
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--template-dir", required=True, type=Path)
    parser.add_argument("--records-dir", default="records")
    parser.add_argument("--collision-root", action="append", default=[])
    args = parser.parse_args(argv)

    try:
        return run(
            args.name,
            args.slug,
            args.root.resolve(),
            args.template_dir.resolve(),
            args.records_dir,
            args.collision_root,
        )
    except RuntimeError as exc:
        print_error(str(exc))
        return RUNTIME_ERROR


if __name__ == "__main__":
    sys.exit(main())
