"""Unit tests for repository inventory, compatibility, and safety contracts."""

import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("validate_manifest", ROOT / "scripts" / "validate_manifest.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
PREVIEW_SPEC = importlib.util.spec_from_file_location("preview_costume", ROOT / "scripts" / "preview_costume.py")
PREVIEW = importlib.util.module_from_spec(PREVIEW_SPEC)
PREVIEW_SPEC.loader.exec_module(PREVIEW)
WARDROBE_SPEC = importlib.util.spec_from_file_location("preview_wardrobe_v2", ROOT / "scripts" / "preview_wardrobe_v2.py")
WARDROBE = importlib.util.module_from_spec(WARDROBE_SPEC)
WARDROBE_SPEC.loader.exec_module(WARDROBE)
BUILD_SPEC = importlib.util.spec_from_file_location("validate_build_profiles", ROOT / "scripts" / "validate_build_profiles.py")
BUILD = importlib.util.module_from_spec(BUILD_SPEC)
BUILD_SPEC.loader.exec_module(BUILD)

PANEL_SPEC = importlib.util.spec_from_file_location(
    "preview_plasma_panel_layout", ROOT / "scripts" / "preview_plasma_panel_layout.py"
)
PANEL = importlib.util.module_from_spec(PANEL_SPEC)
PANEL_SPEC.loader.exec_module(PANEL)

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

    def test_upstream_license_declarations_remain_qualified(self):
        manifest = MODULE.load_json(ROOT / "manifests" / "repositories.json")
        projects = {item["name"]: item for item in manifest["repositories"]}
        tailor = projects["penguins-tailor"]["license_status"].lower()
        dexie = projects["Dexie-icons"]["license_status"].lower()
        self.assertIn("readme declares mit", tailor)
        self.assertIn("metadata is null", tailor)
        self.assertIn("root license file is absent", tailor)
        self.assertIn("readme declares gplv3", dexie)
        self.assertIn("metadata is null", dexie)
        self.assertIn("dexter", dexie)
        self.assertIn("before redistribution", dexie)

    def test_bug_412906_is_tracked(self):
        manifest = MODULE.load_json(ROOT / "manifests" / "repositories.json")
        refs = {item["id"]: item for item in manifest["issue_references"]}
        self.assertIn("412906", refs["KDE-412906"]["url"])

    def test_all_runtime_targets_remain_distinct_and_unverified(self):
        matrix = MODULE.load_json(ROOT / "manifests" / "compatibility-matrix.json")
        self.assertEqual(
            {item["id"] for item in matrix["targets"]},
            {"kde-neon", "kairoos", "plasma-desktop", "plasma-bigscreen", "plasma-mobile", "plasma-nano", "maui"},
        )
        for target in matrix["targets"]:
            self.assertEqual(target["status"], "unverified")
            self.assertIsNone(target["plasma_version"])
            self.assertIsNone(target["qt_version"])

    def test_preview_planner_only_formats_declared_changes(self):
        plan = PREVIEW.build_plan({
            "schema_version": 1,
            "packages_add": ["plasma-widgets"],
            "files_write": ["~/.config/example.conf"],
        })
        self.assertEqual(plan, [
            "packages_add: plasma-widgets",
            "files_write: ~/.config/example.conf",
        ])

    def test_preview_planner_rejects_hooks(self):
        with self.assertRaisesRegex(ValueError, "hooks"):
            PREVIEW.build_plan({"schema_version": 1, "hooks": ["echo unsafe"]})

    def test_preview_planner_rejects_malformed_fields(self):
        with self.assertRaisesRegex(ValueError, "packages_add"):
            PREVIEW.build_plan({"schema_version": 1, "packages_add": ["ok", 3]})


class PlasmaPanelLayoutPreviewTests(unittest.TestCase):
    def test_example_layout_produces_read_only_plan(self):
        data = MODULE.load_json(ROOT / "examples" / "plasma-panel-layout.json")
        plan = PANEL.build_plan(data)
        self.assertIn("panel main-bottom: location=bottom, height=48", plan)
        self.assertIn("  widget: org.kde.plasma.digitalclock", plan)
        self.assertTrue(any("preview-only" in line for line in plan))

    def test_rejects_arbitrary_script_and_destructive_keys(self):
        data = {"schema_version": 1, "profile_id": "unsafe", "panels": [], "script": "panels().forEach(panel => panel.remove())"}
        with self.assertRaisesRegex(ValueError, "unsupported layout keys"):
            PANEL.build_plan(data)
        data.pop("script")
        data["remove_existing"] = True
        with self.assertRaisesRegex(ValueError, "unsupported layout keys"):
            PANEL.build_plan(data)

    def test_rejects_unknown_widget_ids(self):
        data = MODULE.load_json(ROOT / "examples" / "plasma-panel-layout.json")
        data["panels"][0]["widgets"].append("org.example.arbitrary")
        with self.assertRaisesRegex(ValueError, "unsupported widget IDs"):
            PANEL.build_plan(data)

    def test_rejects_duplicate_panel_and_widget_ids(self):
        data = MODULE.load_json(ROOT / "examples" / "plasma-panel-layout.json")
        data["panels"].append(dict(data["panels"][0]))
        with self.assertRaisesRegex(ValueError, "unique"):
            PANEL.build_plan(data)
        data = MODULE.load_json(ROOT / "examples" / "plasma-panel-layout.json")
        data["panels"][0]["widgets"].append(data["panels"][0]["widgets"][0])
        with self.assertRaisesRegex(ValueError, "duplicate widget"):
            PANEL.build_plan(data)

    def test_rejects_invalid_height_and_non_string_widget(self):
        data = MODULE.load_json(ROOT / "examples" / "plasma-panel-layout.json")
        data["panels"][0]["height"] = True
        with self.assertRaisesRegex(ValueError, "height"):
            PANEL.build_plan(data)
        data = MODULE.load_json(ROOT / "examples" / "plasma-panel-layout.json")
        data["panels"][0]["widgets"][0] = {"id": "org.kde.plasma.kickoff"}
        with self.assertRaisesRegex(ValueError, "widget ID strings"):
            PANEL.build_plan(data)

    def test_rejects_non_string_location_and_boolean_schema_version(self):
        data = MODULE.load_json(ROOT / "examples" / "plasma-panel-layout.json")
        data["panels"][0]["location"] = ["bottom"]
        with self.assertRaisesRegex(ValueError, "location"):
            PANEL.build_plan(data)
        data = MODULE.load_json(ROOT / "examples" / "plasma-panel-layout.json")
        data["schema_version"] = True
        with self.assertRaisesRegex(ValueError, "schema_version"):
            PANEL.build_plan(data)

class WardrobeV2PreviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "v2"
        self.costume = self.root / "costumes" / "sample"
        self.costume.mkdir(parents=True)
        (self.costume / "index.yaml").write_text(
            "name: sample\ndistributions: [trixie]\n"
            "sequence:\n  packages: [plasma-workspace]\n"
            "  accessories: [multimedia]\n",
            encoding="utf-8",
        )
        accessory = self.root / "accessories" / "multimedia"
        accessory.mkdir(parents=True)
        (accessory / "debian.yaml").write_text(
            "name: multimedia\ndistributions: [trixie]\n"
            "sequence:\n  packages: [vlc]\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.temp.cleanup()

    def plan(self):
        return WARDROBE.build_wardrobe_plan(self.costume, self.root, "trixie")

    def test_resolves_index_recipe_and_nested_distribution_accessory(self):
        plan = self.plan()
        self.assertTrue(any("recipe: sample (sample)" in line for line in plan))
        self.assertIn("package intent: plasma-workspace (availability not checked)", plan)
        self.assertTrue(any("recipe: accessories/multimedia (multimedia)" in line for line in plan))
        self.assertIn("package intent: vlc (availability not checked)", plan)

    def test_lists_sysroot_targets_without_copying(self):
        target = self.costume / "sysroot" / "usr" / "share" / "plasma" / "theme"
        target.mkdir(parents=True)
        (target / "metadata.desktop").write_text("[Desktop Entry]\n", encoding="utf-8")
        self.assertIn(
            "sysroot overlay intent: /usr/share/plasma/theme/metadata.desktop (content not copied; review required)",
            self.plan(),
        )

    def test_rejects_sequence_commands(self):
        (self.costume / "index.yaml").write_text(
            "name: unsafe\nsequence:\n  cmds: ['echo unsafe']\n", encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "sequence.cmds"):
            self.plan()

    def test_rejects_repository_operations(self):
        (self.costume / "index.yaml").write_text(
            "name: unsafe\nsequence:\n  repositories:\n    update: true\n", encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "repository configuration"):
            self.plan()

    def test_rejects_distribution_mismatch(self):
        with self.assertRaisesRegex(ValueError, "not requested"):
            WARDROBE.build_wardrobe_plan(self.costume, self.root, "bookworm")

    def test_rejects_preseed_and_script_payloads(self):
        (self.costume / "packages.preseed").write_text("unsafe\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "packages.preseed"):
            self.plan()
        (self.costume / "packages.preseed").unlink()
        (self.costume / "scripts").mkdir()
        with self.assertRaisesRegex(ValueError, "recipe scripts"):
            self.plan()

    def test_rejects_duplicate_yaml_keys(self):
        (self.costume / "index.yaml").write_text(
            "name: sample\nname: overwritten\nsequence: {}\n", encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "duplicate YAML key"):
            self.plan()

    def test_rejects_accessory_path_traversal(self):
        (self.costume / "index.yaml").write_text(
            "name: sample\nsequence:\n  accessories: ['../../outside']\n", encoding="utf-8"
        )
        with self.assertRaisesRegex(ValueError, "unsafe accessory"):
            self.plan()

    def test_rejects_accessory_cycles(self):
        accessory = self.root / "accessories" / "multimedia"
        (accessory / "debian.yaml").write_text(
            "name: multimedia\ndistributions: [trixie]\n"
            "sequence:\n  accessories: [multimedia]\n",
            encoding="utf-8",
        )
        with self.assertRaisesRegex(ValueError, "cycle"):
            self.plan()


class BuildProfileContractTests(unittest.TestCase):
    def test_planning_profiles_are_valid_and_non_executable(self):
        self.assertEqual(BUILD.validate(), [])
        profiles = MODULE.load_json(ROOT / "manifests" / "build-profiles.json")["profiles"]
        self.assertEqual({item["id"] for item in profiles}, {"kde-neon", "kairoos"})
        self.assertTrue(all(item["status"] == "planning" for item in profiles))
        self.assertTrue(all(item["execution_enabled"] is False for item in profiles))
        kinds = {item["id"]: item["profile_kind"] for item in profiles}
        self.assertEqual(kinds, {
            "kde-neon": "development-environment",
            "kairoos": "unclassified-project",
        })

    def test_profile_kind_cannot_be_silently_reclassified(self):
        import json
        data = MODULE.load_json(ROOT / "manifests" / "build-profiles.json")
        data["profiles"][1]["profile_kind"] = "distribution-image"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "profiles.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            errors = BUILD.validate(path)
        self.assertTrue(any("profile_kind does not match" in error for error in errors))

    def test_pinned_profile_without_digest_and_evidence_fails_closed(self):
        import json
        data = MODULE.load_json(ROOT / "manifests" / "build-profiles.json")
        profile = data["profiles"][0]
        profile.update({
            "status": "pinned",
            "distribution": "example",
            "release": "1",
            "base_image": "example:latest",
            "base_image_digest": None,
            "toolchain": "toolchain",
            "source_lock": "sources.lock",
            "build_system": "cmake",
            "build_command": "cmake --build build",
            "evidence": [],
        })
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "profiles.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            errors = BUILD.validate(path)
        self.assertTrue(any("sha256 image digest" in error for error in errors))
        self.assertTrue(any("requires evidence" in error for error in errors))

    def test_kairoos_remains_unclassified_and_panel_script_is_a_blocker(self):
        profiles = MODULE.load_json(ROOT / "manifests" / "build-profiles.json")["profiles"]
        kairoos = next(item for item in profiles if item["id"] == "kairoos")
        self.assertEqual(kairoos["profile_kind"], "unclassified-project")
        self.assertEqual(kairoos["status"], "planning")
        self.assertIs(kairoos["execution_enabled"], False)
        self.assertTrue(any("removes every existing Plasma panel" in item for item in kairoos["blockers"]))
        self.assertTrue((ROOT / "docs" / "kairoos-source-audit.md").is_file())


if __name__ == "__main__":
    unittest.main()
