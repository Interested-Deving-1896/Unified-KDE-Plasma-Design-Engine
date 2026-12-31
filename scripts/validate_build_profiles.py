#!/usr/bin/env python3
"""Fail-closed validation for target build profile planning contracts."""

from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_TARGETS = {"kde-neon", "kairoos"}
EXPECTED_PROFILE_KINDS = {
    "kde-neon": "development-environment",
    "kairoos": "unclassified-project",
}
ALLOWED_PROFILE_KINDS = {"development-environment", "distribution-image", "unclassified-project"}
ALLOWED_STATUSES = {"planning", "pinned", "validated", "blocked"}


def validate(path: Path | None = None) -> list[str]:
    path = path or ROOT / "manifests" / "build-profiles.json"
    errors: list[str] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"build-profiles.json: cannot load manifest: {exc}"]
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        return ["build-profiles.json: expected object with schema_version 1"]
    profiles = data.get("profiles")
    if not isinstance(profiles, list):
        return ["build-profiles.json: profiles must be a list"]
    seen: set[str] = set()
    for index, profile in enumerate(profiles):
        prefix = f"build-profiles.profiles[{index}]"
        if not isinstance(profile, dict):
            errors.append(f"{prefix}: expected object")
            continue
        profile_id = profile.get("id")
        if not isinstance(profile_id, str) or not profile_id or profile_id in seen:
            errors.append(f"{prefix}: invalid or duplicate id")
            continue
        seen.add(profile_id)
        if profile.get("target_id") != profile_id or profile_id not in EXPECTED_TARGETS:
            errors.append(f"{prefix}: unexpected or mismatched target_id")
        profile_kind = profile.get("profile_kind")
        if profile_kind not in ALLOWED_PROFILE_KINDS:
            errors.append(f"{prefix}: invalid profile_kind")
        elif profile_kind != EXPECTED_PROFILE_KINDS.get(profile_id):
            errors.append(f"{prefix}: profile_kind does not match the reviewed target classification")
        status = profile.get("status")
        if status not in ALLOWED_STATUSES:
            errors.append(f"{prefix}: invalid status")
        if profile.get("execution_enabled") is not False:
            errors.append(f"{prefix}: execution_enabled must remain false in this planning contract")
        for key in ("architecture", "network_policy", "artifact_policy"):
            if not isinstance(profile.get(key), str) or not profile[key].strip():
                errors.append(f"{prefix}: {key} must be a non-empty string")
        for key in ("blockers", "evidence"):
            if not isinstance(profile.get(key), list):
                errors.append(f"{prefix}: {key} must be a list")
        if status in {"pinned", "validated"}:
            for key in ("distribution", "release", "base_image", "base_image_digest",
                        "toolchain", "source_lock", "build_system", "build_command"):
                if not isinstance(profile.get(key), str) or not profile[key].strip():
                    errors.append(f"{prefix}: {status} requires pinned {key}")
            if not isinstance(profile.get("base_image_digest"), str) or not profile["base_image_digest"].startswith("sha256:"):
                errors.append(f"{prefix}: pinned/validated profile requires a sha256 image digest")
            if not isinstance(profile.get("evidence"), list) or not profile["evidence"]:
                errors.append(f"{prefix}: pinned/validated profile requires evidence")
        if status == "validated" and profile.get("execution_enabled") is not False:
            errors.append(f"{prefix}: validation records must not enable privileged execution")
    if seen != EXPECTED_TARGETS:
        errors.append(f"build-profiles.json: expected profiles {sorted(EXPECTED_TARGETS)}")
    return errors


if __name__ == "__main__":
    problems = validate()
    if problems:
        for problem in problems:
            print(f"ERROR: {problem}", file=sys.stderr)
        raise SystemExit(1)
    print("Build-profile contract validation passed (planning-only; no builds executed).")
