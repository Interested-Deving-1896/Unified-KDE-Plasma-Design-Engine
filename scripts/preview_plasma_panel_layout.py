#!/usr/bin/env python3
"""Validate and print a declarative Plasma panel layout without applying it."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ALLOWED_WIDGETS = {
    "org.kde.plasma.kickoff",
    "org.kde.plasma.taskmanager",
    "org.kde.plasma.systemtray",
    "org.kde.plasma.digitalclock",
}
ALLOWED_LOCATIONS = {"top", "bottom", "left", "right"}
ROOT_KEYS = {"schema_version", "profile_id", "panels"}
PANEL_KEYS = {"id", "location", "height", "widgets"}
MAX_LAYOUT_BYTES = 256 * 1024


def reject_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Build a JSON object while rejecting repeated keys at every nesting level."""
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def reject_nonstandard_constant(value: str) -> None:
    """Reject NaN and infinities, which are not valid JSON numbers."""
    raise ValueError(f"non-standard JSON numeric constant: {value}")


def parse_layout(text: str) -> object:
    """Parse bounded, strict JSON without duplicate keys or non-standard numbers."""
    if len(text.encode("utf-8")) > MAX_LAYOUT_BYTES:
        raise ValueError(f"layout exceeds the {MAX_LAYOUT_BYTES}-byte size limit")
    return json.loads(
        text,
        object_pairs_hook=reject_duplicate_keys,
        parse_constant=reject_nonstandard_constant,
    )


def build_plan(data: object) -> list[str]:
    """Return a deterministic preview; never executes or applies configuration."""
    if not isinstance(data, dict):
        raise ValueError("layout must be a JSON object")
    unknown = set(data) - ROOT_KEYS
    if unknown:
        raise ValueError(f"unsupported layout keys: {', '.join(sorted(unknown))}")
    if isinstance(data.get("schema_version"), bool) or data.get("schema_version") != 1:
        raise ValueError("schema_version must be 1")
    profile_id = data.get("profile_id")
    if not isinstance(profile_id, str) or not profile_id.strip():
        raise ValueError("profile_id must be a non-empty string")
    panels = data.get("panels")
    if not isinstance(panels, list) or not panels or len(panels) > 8:
        raise ValueError("panels must be a non-empty list with at most 8 entries")

    plan = [f"profile: {profile_id}", f"panels: {len(panels)}"]
    seen_ids: set[str] = set()
    for index, panel in enumerate(panels):
        if not isinstance(panel, dict):
            raise ValueError(f"panels[{index}] must be an object")
        unknown_panel_keys = set(panel) - PANEL_KEYS
        if unknown_panel_keys:
            raise ValueError(
                f"panels[{index}] has unsupported keys: {', '.join(sorted(unknown_panel_keys))}"
            )
        panel_id = panel.get("id")
        if not isinstance(panel_id, str) or not panel_id.strip() or panel_id in seen_ids:
            raise ValueError(f"panels[{index}].id must be a unique non-empty string")
        seen_ids.add(panel_id)

        location = panel.get("location")
        if not isinstance(location, str) or location not in ALLOWED_LOCATIONS:
            raise ValueError(f"panels[{index}].location must be one of {sorted(ALLOWED_LOCATIONS)}")
        height = panel.get("height")
        if isinstance(height, bool) or not isinstance(height, int) or not 24 <= height <= 256:
            raise ValueError(f"panels[{index}].height must be an integer from 24 to 256")

        widgets = panel.get("widgets")
        if not isinstance(widgets, list) or not widgets or len(widgets) > 16:
            raise ValueError(f"panels[{index}].widgets must be a non-empty list with at most 16 entries")
        if any(not isinstance(widget, str) for widget in widgets):
            raise ValueError(f"panels[{index}].widgets must contain widget ID strings only")
        if len(widgets) != len(set(widgets)):
            raise ValueError(f"panels[{index}].widgets must not contain duplicate widget IDs")
        unsupported = sorted(set(widgets) - ALLOWED_WIDGETS)
        if unsupported:
            raise ValueError(f"panels[{index}] contains unsupported widget IDs: {', '.join(unsupported)}")

        plan.append(f"panel {panel_id}: location={location}, height={height}")
        plan.extend(f"  widget: {widget}" for widget in widgets)

    plan.append("safety: preview-only; no panel is created, removed, or modified")
    plan.append("safety: no JavaScript, DBus, subprocess, package manager, or privileged operation is executed")
    return plan


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("layout", type=Path, help="path to a declarative JSON panel layout")
    args = parser.parse_args()
    try:
        if args.layout.stat().st_size > MAX_LAYOUT_BYTES:
            raise ValueError(f"layout exceeds the {MAX_LAYOUT_BYTES}-byte size limit")
        data = parse_layout(args.layout.read_text(encoding="utf-8"))
        for line in build_plan(data):
            print(line)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
