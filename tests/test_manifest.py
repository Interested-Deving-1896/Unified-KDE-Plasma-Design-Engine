"""Unit tests for repository inventory and safety contracts."""

import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("validate_manifest", ROOT / "scripts" / "validate_manifest.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ManifestTests(unittest.TestCase):
    def test_manifest_is_valid(self):
        self.assertEqual(MODULE.validate(), [])

    def test_inventory_has_unique_names(self):
        manifest = MODULE.load_json(ROOT / "manifests" / "repositories.json")
        names = [item["name"] for item in manifest["repositories"]]
        self.assertEqual(len(names), len(set(names)))

    def test_nonstandard_upstream_branch_is_preserved(self):
        manifest = MODULE.load_json(ROOT / "manifests" / "repositories.json")
        projects = {item["name"]: item for item in manifest["repositories"]}
        self.assertEqual(projects["plasma-wallpaper-updater"]["default_branch"], "fix-it")

    def test_configuration_tools_have_distinct_maturity_roles(self):
        manifest = MODULE.load_json(ROOT / "manifests" / "repositories.json")
        projects = {item["name"]: item for item in manifest["repositories"]}
        self.assertEqual(projects["konsave"]["integration"], "integration-reference")
        self.assertEqual(projects["PlasmaConfSaver"]["integration"], "historical-reference")

    def test_new_integration_candidates_are_tracked(self):
        manifest = MODULE.load_json(ROOT / "manifests" / "repositories.json")
        projects = {item["name"]: item for item in manifest["repositories"]}
        self.assertEqual(projects["penguins-wardrobe"]["integration"], "system-provisioning")
        self.assertEqual(projects["penguins-tailor"]["integration"], "system-provisioning")
        self.assertEqual(projects["tokamak-session"]["integration"], "session-integration")
        self.assertEqual(projects["Linexin-Launcher"]["integration"], "workspace-application")

    def test_external_design_resources_are_tracked_without_import(self):
        resources = MODULE.load_json(ROOT / "manifests" / "design-resources.json")["resources"]
        ids = {item["id"] for item in resources}
        self.assertIn("tokamak-design-spec", ids)
        self.assertIn("kde-store-1324206", ids)
        store = next(item for item in resources if item["id"] == "kde-store-1324206")
        self.assertEqual(store["status"], "metadata-review-required")

    def test_bug_412906_is_tracked(self):
        manifest = MODULE.load_json(ROOT / "manifests" / "repositories.json")
        refs = {item["id"]: item for item in manifest["issue_references"]}
        self.assertIn("412906", refs["KDE-412906"]["url"])


if __name__ == "__main__":
    unittest.main()
