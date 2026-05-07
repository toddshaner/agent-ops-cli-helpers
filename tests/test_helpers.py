from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = REPO_ROOT / "examples"
TMP_ROOT = REPO_ROOT / "tmp"


def run_module(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", *args],
        cwd=cwd or REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


class HelperTests(unittest.TestCase):
    def setUp(self) -> None:
        TMP_ROOT.mkdir(exist_ok=True)

    def test_root_and_count_audits_pass_on_sample_workspace(self) -> None:
        root = EXAMPLES / "sample-workspace"

        root_result = run_module(
            "agent_ops_helpers.audit_root",
            "--root",
            str(root),
            "--config",
            str(EXAMPLES / "configs" / "audit_root.json"),
        )
        self.assertEqual(root_result.returncode, 0, root_result.stderr)
        self.assertIn("Status: PASS", root_result.stdout)

        count_result = run_module(
            "agent_ops_helpers.audit_counts",
            "--root",
            str(root),
            "--config",
            str(EXAMPLES / "configs" / "counts.json"),
        )
        self.assertEqual(count_result.returncode, 0, count_result.stderr)
        self.assertIn("Status: PASS", count_result.stdout)

    def test_propagation_search_finds_expected_term(self) -> None:
        result = run_module(
            "agent_ops_helpers.propagation_search",
            "--root",
            str(EXAMPLES / "sample-workspace"),
            "--config",
            str(EXAMPLES / "configs" / "destinations.json"),
            "style guard",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Destinations: 4", result.stdout)
        self.assertIn("Status: MATCH", result.stdout)

    def test_scaffold_record_preflights_and_handles_collisions(self) -> None:
        with tempfile.TemporaryDirectory(dir=TMP_ROOT) as tmp:
            tmp_path = Path(tmp)
            workspace = tmp_path / "workspace"
            shutil.copytree(EXAMPLES / "sample-workspace", workspace)

            happy = run_module(
                "agent_ops_helpers.scaffold_record",
                "Acme Logistics",
                "acme-logistics",
                "--root",
                str(workspace),
                "--template-dir",
                str(workspace / "templates" / "record-build"),
            )
            self.assertEqual(happy.returncode, 0, happy.stderr)
            created = workspace / "records" / "acme-logistics"
            self.assertTrue(created.is_dir())
            self.assertEqual(len(list(created.glob("*.md"))), 6)

            nested = workspace / "archive" / "records" / "legacy-example"
            nested.mkdir(parents=True)
            collision = run_module(
                "agent_ops_helpers.scaffold_record",
                "Legacy Example",
                "legacy-example",
                "--root",
                str(workspace),
                "--template-dir",
                str(workspace / "templates" / "record-build"),
                "--collision-root",
                "archive",
            )
            self.assertEqual(collision.returncode, 2)
            self.assertFalse((workspace / "records" / "legacy-example").exists())

    def test_style_lint_reports_banned_terms(self) -> None:
        with tempfile.TemporaryDirectory(dir=TMP_ROOT) as tmp:
            draft = Path(tmp) / "draft.md"
            draft.write_text("This is a game-changing synergy note.", encoding="utf-8")
            result = run_module(
                "agent_ops_helpers.lint_style",
                "--rules",
                str(EXAMPLES / "configs" / "style_rules.json"),
                "--mode",
                "cold-outreach",
                str(draft),
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("banned term", result.stdout)


if __name__ == "__main__":
    unittest.main()
