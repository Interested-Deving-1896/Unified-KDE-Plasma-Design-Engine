#!/usr/bin/env python3
"""Validate the initial Unified KDE Plasma Design Engine manifests."""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
OWNER = "Interested-Deving-1896"
ALLOWED_INTEGRATIONS = {
    "upstream-component", "engineering-reference", "engineering-tool",
    "optional-integration", "build-reference", "form-factor-shell",
    "workspace-application", "developer-tools", "setup-experience",
    "test-reference", "upstream-assets", "integration-reference",
    "historical-reference", "system-provisioning", "session-integration",
}
REQUIRED_TARGETS = {
    "kde-neon", "kairoos", "plasma-desktop", "plasma-bigscreen",
    "plasma-mobile", "plasma-nano", "maui",
}


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f"{path}: top-level JSON value must be an object")
    return value


def validate() -> list[str]:
    errors: list[str] = []
    manifest = load_json(ROOT / "manifests" / "repositories.json")
    contracts = load_json(ROOT / "manifests" / "integration-contracts.json")

    if manifest.get("schema_version") != 1:
        errors.append("repositories.json: unsupported schema_version")

    repositories = manifest.get("repositories")
    if not isinstance(repositories, list) or not repositories:
        errors.append("repositories.json: repositories must be a non-empty list")
        repositories = []

    seen: set[str] = set()
    for index, item in enumerate(repositories):
        if not isinstance(item, dict):
            errors.append(f"repositories[{index}]: expected object")
            continue
        required = ("name", "owner", "url", "default_branch", "domain", "description", "integration")
        missing = [key for key in required if not isinstance(item.get(key), str) or not item[key].strip()]
        if missing:
            errors.append(f"repositories[{index}]: missing/empty fields: {', '.join(missing)}")
            continue
        name = item["name"]
        if name in seen:
            errors.append(f"repositories[{index}]: duplicate repository {name}")
        seen.add(name)
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
            errors.append(f"repositories[{index}]: invalid repository name {name!r}")
        if item["owner"] != OWNER or item["url"] != f"https://github.com/{OWNER}/{name}":
            errors.append(f"repositories[{index}]: URL/owner does not match canonical repository")
        if item["integration"] not in ALLOWED_INTEGRATIONS:
            errors.append(f"repositories[{index}]: unknown integration mode {item['integration']!r}")

    required_names = {
        "union", "xutils", "plasmasvg", "plasma-framework", "plasma-pk-updates",
        "plasma-wallpaper-updater", "plasma-assist", "kdesdk-devenv-dependencies",
        "plasma-mobile", "plasma-desktop", "plasma-bigscreen", "plasma-nano",
        "plasma-sdk", "plasma-welcome", "libplasma", "plasma-browser-integration",
        "plasma-setup", "workspace-recovery-assistant", "plasma-workspace",
        "plasma-tests", "plasma-workspace-wallpapers", "kmenuedit",
        "plasma-integration", "plasma-systemd-integration", "workspace-mcp-server",
        "konsave", "PlasmaConfSaver",
    }
    if not required_names.issubset(seen):
        errors.append(f"repositories.json: missing required projects {sorted(required_names - seen)}")

    if len(seen) != len(repositories):
        errors.append("repositories.json: one or more repository entries are malformed")

    issue_refs = manifest.get("issue_references", [])
    if not any(
        isinstance(issue, dict)
        and issue.get("id") == "KDE-412906"
        and issue.get("url") == "https://bugs.kde.org/show_bug.cgi?id=412906"
        for issue in issue_refs
    ):
        errors.append("repositories.json: KDE Bug 412906 requirement reference is missing")

    design_resources = load_json(ROOT / "manifests" / "design-resources.json")
    if design_resources.get("schema_version") != 1:
        errors.append("design-resources.json: unsupported schema_version")
    resources = design_resources.get("resources")
    if not isinstance(resources, list) or not resources:
        errors.append("design-resources.json: resources must be a non-empty list")
        resources = []
    resource_ids: set[str] = set()
    for index, item in enumerate(resources):
        if not isinstance(item, dict) or not all(isinstance(item.get(key), str) and item[key].strip() for key in ("id", "url", "role", "status")):
            errors.append(f"design-resources[{index}]: missing required fields")
            continue
        if item["id"] in resource_ids:
            errors.append(f"design-resources[{index}]: duplicate resource id {item['id']}")
        resource_ids.add(item["id"])
        if not item["url"].startswith(("https://", "http://")):
            errors.append(f"design-resources[{index}]: URL must be HTTP(S)")

    compatibility = load_json(ROOT / "manifests" / "compatibility-matrix.json")
    if compatibility.get("schema_version") != 1:
        errors.append("compatibility-matrix.json: unsupported schema_version")
    targets = compatibility.get("targets")
    if not isinstance(targets, list):
        errors.append("compatibility-matrix.json: targets must be a list")
        targets = []
    target_ids: set[str] = set()
    for index, target in enumerate(targets):
        if not isinstance(target, dict):
            errors.append(f"compatibility-matrix.targets[{index}]: expected object")
            continue
        target_id = target.get("id")
        if not isinstance(target_id, str) or not target_id.strip() or target_id in target_ids:
            errors.append(f"compatibility-matrix.targets[{index}]: invalid or duplicate id")
            continue
        target_ids.add(target_id)
        if target.get("status") == "unverified" and (target.get("plasma_version") is not None or target.get("qt_version") is not None):
            errors.append(f"compatibility-matrix.targets[{index}]: unverified target cannot claim Plasma/Qt versions")
        if not isinstance(target.get("evidence"), list):
            errors.append(f"compatibility-matrix.targets[{index}]: evidence must be a list")
    if target_ids != REQUIRED_TARGETS:
        errors.append(f"compatibility-matrix.json: target set must remain distinct: {sorted(REQUIRED_TARGETS)}")

    components = compatibility.get("components")
    if not isinstance(components, list):
        errors.append("compatibility-matrix.json: components must be a list")
        components = []
    for index, component in enumerate(components):
        if not isinstance(component, dict) or not isinstance(component.get("target_ids"), list):
            errors.append(f"compatibility-matrix.components[{index}]: malformed component")
            continue
        unknown_targets = set(component["target_ids"]) - target_ids
        if unknown_targets:
            errors.append(f"compatibility-matrix.components[{index}]: unknown targets {sorted(unknown_targets)}")

    if contracts.get("schema_version") != 1:
        errors.append("integration-contracts.json: unsupported schema_version")
    contract_items = contracts.get("contracts")
    if not isinstance(contract_items, list) or not contract_items:
        errors.append("integration-contracts.json: contracts must be a non-empty list")
        contract_items = []
    contract_ids: set[str] = set()
    for item in contract_items:
        if not isinstance(item, dict) or not item.get("id") or not isinstance(item.get("invariants"), list):
            errors.append("integration-contracts.json: malformed contract")
            continue
        if item["id"] in contract_ids:
            errors.append(f"integration-contracts.json: duplicate contract {item['id']}")
        contract_ids.add(item["id"])

    configuration = next((item for item in contract_items if item.get("id") == "configuration-profile"), {})
    invariants = " ".join(configuration.get("invariants", [])).lower()
    for phrase in ("secrets excluded", "explicit confirmation", "rollback"):
        if phrase not in invariants:
            errors.append(f"integration-contracts.json: configuration-profile missing {phrase!r} invariant")

    return errors


if __name__ == "__main__":
    try:
        problems = validate()
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
    if problems:
        for problem in problems:
            print(f"ERROR: {problem}", file=sys.stderr)
        raise SystemExit(1)
    print("Manifest validation passed.")
