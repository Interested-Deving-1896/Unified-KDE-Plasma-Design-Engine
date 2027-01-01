"""Regression tests for externally hosted upstream project references."""

import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "validate_manifest", ROOT / "scripts" / "validate_manifest.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ExternalUpstreamResourceTests(unittest.TestCase):
    def test_requested_upstreams_are_tracked_without_vendoring(self):
        manifest = MODULE.load_json(ROOT / "manifests" / "design-resources.json")
        resources = {item["id"]: item for item in manifest["resources"]}
        self.assertIn("plasma-studio", resources)
        self.assertIn("exposition", resources)
        self.assertEqual(
            resources["plasma-studio"]["url"],
            "https://invent.kde.org/niccolove/plasma-studio",
        )
        self.assertEqual(
            resources["exposition"]["url"],
            "https://invent.kde.org/niccolove/exposition",
        )

    def test_plasma_studio_is_not_promoted_to_runtime_dependency(self):
        manifest = MODULE.load_json(ROOT / "manifests" / "design-resources.json")
        studio = next(
            item for item in manifest["resources"] if item["id"] == "plasma-studio"
        )
        self.assertEqual(
            studio["role"], "optional-creative-application-and-qml-library-reference"
        )
        self.assertEqual(studio["status"], "early-alpha-security-review-required")
        self.assertIn("arbitrary code", studio["notes"])

    def test_exposition_stays_unclassified_until_source_review(self):
        manifest = MODULE.load_json(ROOT / "manifests" / "design-resources.json")
        exposition = next(
            item for item in manifest["resources"] if item["id"] == "exposition"
        )
        self.assertEqual(exposition["role"], "unclassified-upstream-project")
        self.assertEqual(exposition["status"], "source-review-required")
        self.assertIn("Do not infer", exposition["notes"])


if __name__ == "__main__":
    unittest.main()
