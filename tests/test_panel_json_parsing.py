"""Strict JSON parsing tests for the Plasma panel preview planner."""

import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "preview_plasma_panel_layout",
    ROOT / "scripts" / "preview_plasma_panel_layout.py",
)
PANEL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PANEL)


class PlasmaPanelJsonParsingTests(unittest.TestCase):
    def test_accepts_valid_layout_json(self):
        parsed = PANEL.parse_layout(
            '{"schema_version":1,"profile_id":"sample","panels":'
            '[{"id":"bottom","location":"bottom","height":48,'
            '"widgets":["org.kde.plasma.kickoff"]}]}'
        )
        self.assertEqual(PANEL.build_plan(parsed)[0], "profile: sample")

    def test_rejects_duplicate_root_key(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON key: schema_version"):
            PANEL.parse_layout(
                '{"schema_version":1,"schema_version":1,'
                '"profile_id":"sample","panels":[]}'
            )

    def test_rejects_duplicate_nested_panel_key(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON key: height"):
            PANEL.parse_layout(
                '{"schema_version":1,"profile_id":"sample","panels":['
                '{"id":"bottom","location":"bottom","height":48,'
                '"height":64,"widgets":["org.kde.plasma.kickoff"]}]}'
            )

    def test_rejects_nan_and_infinity_constants(self):
        for constant in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(constant=constant):
                with self.assertRaisesRegex(ValueError, "non-standard JSON numeric constant"):
                    invalid_json = (
                        '{"schema_version":1,"profile_id":"sample","panels":[],'
                        '"extra":' + constant + '}'
                    )
                    PANEL.parse_layout(invalid_json)

    def test_rejects_oversized_layout_text(self):
        with self.assertRaisesRegex(ValueError, "size limit"):
            PANEL.parse_layout(" " * (PANEL.MAX_LAYOUT_BYTES + 1))


if __name__ == "__main__":
    unittest.main()
