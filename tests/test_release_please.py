"""Release Please and GitHub Actions workflow configuration regression tests."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS_DIR = ROOT / ".github" / "workflows"
SEMVER = re.compile(
    r"^(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)"
    r"(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)
USES_LINE = re.compile(r"^\s*(?:-\s*)?uses:\s*([^\s#]+)")
PINNED_ACTION = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+@[0-9a-f]{40}$")


class ReleasePleaseConfigurationTests(unittest.TestCase):
    def test_manifest_matches_version_file(self) -> None:
        manifest = json.loads(
            (ROOT / ".release-please-manifest.json").read_text(encoding="utf-8")
        )
        version = (ROOT / "version.txt").read_text(encoding="utf-8").strip()

        self.assertEqual(manifest, {".": version})
        self.assertRegex(version, SEMVER)

    def test_root_package_uses_hardened_simple_release_config(self) -> None:
        config = json.loads(
            (ROOT / "release-please-config.json").read_text(encoding="utf-8")
        )

        self.assertEqual(
            config["packages"]["."],
            {
                "bump-minor-pre-major": True,
                "draft": True,
                "include-component-in-tag": False,
                "include-v-in-tag": True,
                "initial-version": "0.1.0",
                "package-name": "agent-skills",
                "release-type": "simple",
                "versioning": "default",
            },
        )

    def test_release_workflow_separates_draft_publish_and_pr_jobs(self) -> None:
        workflow = (WORKFLOWS_DIR / "release-please.yml").read_text(encoding="utf-8")

        self.assertIn(
            "googleapis/release-please-action@45996ed1f6d02564a971a2fa1b5860e934307cf7",
            workflow,
        )
        self.assertIn("actions/create-github-app-token@", workflow)
        self.assertIn("skip-github-pull-request: true", workflow)
        self.assertIn("skip-github-release: true", workflow)
        self.assertIn("--draft=false", workflow)
        self.assertIn("RELEASE_APP_CLIENT_ID", workflow)
        self.assertIn("RELEASE_APP_PRIVATE_KEY", workflow)
        self.assertNotIn("RELEASE_PLEASE_TOKEN", workflow)

    def test_all_workflows_pin_actions_to_full_commit_shas(self) -> None:
        workflow_files = sorted(WORKFLOWS_DIR.glob("*.yml"))
        self.assertTrue(workflow_files, "expected workflow files")

        for path in workflow_files:
            content = path.read_text(encoding="utf-8")
            with self.subTest(workflow=path.name):
                self.assertNotIn("ubuntu-latest", content)
                matches = [
                    match.group(1)
                    for line in content.splitlines()
                    if (match := USES_LINE.match(line))
                ]
                self.assertTrue(matches, f"expected uses: steps in {path.name}")
                for ref in matches:
                    if ref.startswith("./"):
                        continue
                    self.assertRegex(
                        ref,
                        PINNED_ACTION,
                        f"{path.name} must pin {ref!r} to a 40-char commit SHA",
                    )


if __name__ == "__main__":
    unittest.main()
